"""Paper-trading API for V7.1 Section 12.

All endpoints are paper/simulated-only. The execution guardrails reject any
non-paper mode before state changes, and responses are validated against the
canonical contracts in ``app.schemas.paper_trade``.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import TypeAdapter
from sqlalchemy import select

from app.core.config import Settings
from app.core.execution_guard import ExecutionMode, LiveOrderBlocked, require_paper
from app.db.models import paper_accounts
from app.db.session import engine
from app.schemas.paper_trade import (
    AccountSummary,
    PlaceOrderRequest,
    PlaceOrderResponse,
    PortfolioResponse,
)
from app.services.paper_trade import (
    InsufficientFunds,
    PaperAccountNotFound,
    PaperTradeEngine,
    money,
)
from app.services.risk import RiskEngine

router = APIRouter(prefix="/api/v1/paper-trade", tags=["Paper trading (simulated)"])

OrderAdapter = TypeAdapter(PlaceOrderResponse)
PortfolioAdapter = TypeAdapter(PortfolioResponse)
AccountAdapter = TypeAdapter(AccountSummary)

UserId = Annotated[UUID, Query(description="User owning the paper account")]
Mode = Annotated[
    ExecutionMode,
    Query(description="Execution mode (paper-only; live is rejected)"),
]


def get_settings() -> Settings:
    return Settings()


def _db(settings: Settings):
    url = settings.database_url
    if not url:
        raise HTTPException(503, "Paper trading unavailable: no database configured")
    return engine(url)


async def _account_id(conn, user_id: UUID) -> UUID:
    row = (
        await conn.execute(
            select(paper_accounts.c.id).where(paper_accounts.c.user_id == user_id)
        )
    ).first()
    if row is None:
        # Auto-create a virtual paper account so guest/demo users can trade.
        created = await PaperTradeEngine(conn).create_account(user_id)
        return created["id"]
    return row[0]


def _parse_marks(request: Request) -> dict[str, Decimal]:
    """Parse repeated ``?mark=TICKER:PRICE`` query params into a price snapshot.

    Deliberately offline: prices come from the caller, never from the network.
    """
    marks: dict[str, Decimal] = {}
    for value in request.query_params.getlist("mark"):
        if ":" not in value:
            raise HTTPException(422, f"Invalid mark '{value}'; expected TICKER:PRICE")
        ticker, price = value.split(":", 1)
        marks[ticker.strip().upper()] = money(price)
    return marks


@router.post("/account", status_code=201, response_model=AccountSummary)
async def create_account(
    user_id: UserId,
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> AccountSummary:
    """Create (or return) a virtual paper account. Simulated money only."""
    db = _db(settings)
    async with db.begin() as conn:
        try:
            account = await PaperTradeEngine(conn).create_account(user_id)
        except Exception as exc:  # pragma: no cover - depends on DB backend
            raise HTTPException(500, f"Failed to create paper account: {exc}") from exc
    return AccountAdapter.validate_python(
        {
            "account_id": account["id"],
            "user_id": account["user_id"],
            "currency": account["currency"],
            "cash_balance": money(account["cash_balance"]),
            "initial_capital": money(account["initial_capital"]),
        }
    )


@router.post("/orders", response_model=PlaceOrderResponse)
async def place_order(
    body: PlaceOrderRequest,
    user_id: UserId,
    mode: Mode = ExecutionMode.PAPER,
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> PlaceOrderResponse:
    """Place a simulated buy/sell order. Live orders are blocked by guardrails."""
    db = _db(settings)
    async with db.begin() as conn:
        try:
            require_paper(mode)
            account_id = await _account_id(conn, user_id)
            result = await PaperTradeEngine(conn).place_order(
                account_id=account_id,
                ticker=body.ticker,
                side=body.side,
                quantity=body.quantity,
                execution_price=body.execution_price,
                fee=body.fee,
                thesis_note=body.thesis_note,
                mode=mode,
            )
        except LiveOrderBlocked:
            raise HTTPException(409, "Live orders are disabled: paper-only execution")
        except PaperAccountNotFound as exc:
            raise HTTPException(404, str(exc)) from exc
        except InsufficientFunds as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
    position = result["positions"][0] if result["positions"] else None
    return OrderAdapter.validate_python(
        {
            "account_id": result["account_id"],
            "ticker": position["ticker"] if position else body.ticker,
            "side": body.side,
            "quantity": money(position["quantity"])
            if position
            else money(body.quantity),
            "execution_price": money(body.execution_price),
            "fee": money(body.fee),
            "cash_balance": result["cash_balance"],
            "realised_pnl": result["realised_pnl"],
            "trade_count": result["trade_count"],
        }
    )


@router.get("/portfolio", response_model=PortfolioResponse)
async def portfolio(
    request: Request,
    user_id: UserId,
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> PortfolioResponse:
    """Deterministic portfolio value and P&L.

    Supply mark prices with repeated ``?mark=TICKER:PRICE`` query params. Any
    ticker without a mark is valued at average entry price, so accounting never
    depends on live market data.
    """
    marks = _parse_marks(request)
    db = _db(settings)
    async with db.begin() as conn:
        try:
            account_id = await _account_id(conn, user_id)
        except PaperAccountNotFound as exc:
            raise HTTPException(404, str(exc)) from exc
        engine_risk = RiskEngine(marks)
        data = await engine_risk.portfolio(conn, account_id)
    return PortfolioAdapter.validate_python(data | {"mode": "paper"})


@router.get("/account", response_model=AccountSummary)
async def get_account(
    user_id: UserId,
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> AccountSummary:
    db = _db(settings)
    async with db.begin() as conn:
        try:
            account_id = await _account_id(conn, user_id)
        except PaperAccountNotFound as exc:
            raise HTTPException(404, str(exc)) from exc
        account = (
            await conn.execute(
                select(paper_accounts).where(paper_accounts.c.id == account_id)
            )
        ).mappings().first()
    return AccountAdapter.validate_python(
        {
            "account_id": account["id"],
            "user_id": account["user_id"],
            "currency": account["currency"],
            "cash_balance": money(account["cash_balance"]),
            "initial_capital": money(account["initial_capital"]),
        }
    )
