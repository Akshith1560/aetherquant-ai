"""V7.1 Section 12: deterministic risk / P&L accounting.

Prices are injected (never fetched live), so the same ledger + mark snapshot
always yields identical P&L, drawdown and returns. Zero network calls.

Tests are synchronous and drive the async engine through ``asyncio.run()`` so
they do not require the ``pytest-asyncio`` plugin.
"""

import asyncio
import uuid
from decimal import Decimal
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.db.models import metadata
from app.services.paper_trade import PaperTradeEngine
from app.services.risk import RiskEngine


def _run(coro):
    return asyncio.run(coro)


async def _init_db(eng: AsyncEngine) -> None:
    async with eng.begin() as conn:
        await conn.run_sync(metadata.create_all)


@pytest.fixture
def engine() -> AsyncEngine:
    eng = create_async_engine(f"sqlite+aiosqlite:///{uuid.uuid4()}.db")
    _run(_init_db(eng))
    yield eng
    eng.sync_engine.dispose()


async def _seed(eng: AsyncEngine, account_id, trades) -> UUID:
    async with eng.begin() as conn:
        engine_ = PaperTradeEngine(conn)
        account = await engine_.create_account(
            account_id, currency="USD", initial_capital="10000.00"
        )
        actual_id: UUID = account["id"]
        for ticker, side, qty, price, fee in trades:
            await engine_.place_order(
                actual_id, ticker, side, qty, price, fee, mode="paper",
            )
    return actual_id


def test_portfolio_pnl_is_deterministic_given_marks(engine: AsyncEngine) -> None:
    account_id = uuid.uuid4()
    actual_id = _run(
        _seed(
            engine,
            account_id,
            [
                ("AAPL", "BUY", "10", "150.00", "1.00"),
                ("AAPL", "SELL", "4", "160.00", "1.00"),
            ],
        )
    )

    async def scenario() -> dict:
        async with engine.begin() as conn:
            return await RiskEngine({"AAPL": "170.00"}).portfolio(conn, actual_id)

    data = _run(scenario())

    # cash = 10000 - 1501 + 639 = 9138
    assert data["cash_balance"] == Decimal("9138.00")
    # 6 remaining AAPL @ mark 170, entry 150 => unrealised 120
    assert data["positions"][0]["unrealised_pnl"] == Decimal("120.00")
    assert data["positions"][0]["market_value"] == Decimal("1020.00")
    assert data["total_value"] == Decimal("10158.00")
    # realised: -(150*10) - 1 + (160*4) - 1 = -1501 + 639 = -862
    assert data["realised_pnl"] == Decimal("-862.00")
    assert data["trade_count"] == 2


def test_missing_mark_falls_back_to_entry_price_stably(
    engine: AsyncEngine,
) -> None:
    account_id = uuid.uuid4()
    actual_id = _run(
        _seed(engine, account_id, [("TCS.NS", "BUY", "2", "3000.00", "0.00")])
    )

    async def scenario() -> dict:
        async with engine.begin() as conn:
            return await RiskEngine({}).portfolio(conn, actual_id)

    data = _run(scenario())
    # No mark supplied => valued at average entry, zero unrealised PnL.
    assert data["positions"][0]["mark_price"] == Decimal("3000.00")
    assert data["positions"][0]["unrealised_pnl"] == Decimal(0)
    # cash = 10000 - 6000 = 4000; market value = 2 * 3000 = 6000; total = 10000.
    assert data["total_value"] == Decimal("10000.00")


def test_drawdown_is_deterministic(engine: AsyncEngine) -> None:
    account_id = uuid.uuid4()
    actual_id = _run(
        _seed(
            engine,
            account_id,
            [
                ("AAPL", "BUY", "10", "100.00", "0.00"),
                ("AAPL", "SELL", "10", "120.00", "0.00"),
                ("AAPL", "BUY", "10", "110.00", "0.00"),
                ("AAPL", "SELL", "10", "90.00", "0.00"),
            ],
        )
    )

    async def scenario() -> dict:
        async with engine.begin() as conn:
            return await RiskEngine({}).portfolio(conn, actual_id)

    data = _run(scenario())
    # Running cash: 10000 -> 9000 (buy) -> 10200 (sell, peak) -> 9100 (buy)
    # -> 10000 (sell). Peak 10200, largest drawdown = 10200 - 9100 = 1100.
    assert data["max_drawdown"] == Decimal("1100.00")


def test_return_percent_matches_total_value(engine: AsyncEngine) -> None:
    account_id = uuid.uuid4()
    actual_id = _run(
        _seed(engine, account_id, [("AAPL", "BUY", "10", "150.00", "1.00")])
    )

    async def scenario() -> dict:
        async with engine.begin() as conn:
            return await RiskEngine({"AAPL": "150.00"}).portfolio(conn, actual_id)

    data = _run(scenario())
    # total_value = 8499 + 1500 = 9999; initial 10000 => return -0.01%
    assert data["total_value"] == Decimal("9999.00")
    assert data["return_pct"] == Decimal("-0.01")
