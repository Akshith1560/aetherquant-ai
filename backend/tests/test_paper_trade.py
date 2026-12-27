"""V7.1 Section 12: deterministic paper-trading engine.

Tests run against a throwaway SQLite database with synthetic fixtures. No live
market data, no brokerage, no network calls: every price and quantity is
injected, so results are fully deterministic.

Tests are synchronous and drive the async engine through ``asyncio.run()`` so
they do not require the ``pytest-asyncio`` plugin.
"""

import asyncio
import uuid
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.execution_guard import ExecutionMode, LiveOrderBlocked
from app.db.models import metadata
from app.services.paper_trade import (
    InsufficientFunds,
    PaperAccountNotFound,
    PaperTradeEngine,
    money,
)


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


@pytest.fixture
def account(engine: AsyncEngine):
    async def create() -> tuple[AsyncEngine, uuid.UUID]:
        async with engine.begin() as conn:
            engine_ = PaperTradeEngine(conn)
            acct = await engine_.create_account(
                uuid.uuid4(), currency="USD", initial_capital="10000.00"
            )
        return engine, acct["id"]

    return _run(create())


def test_money_quantises_deterministically() -> None:
    assert money("10.005") == Decimal("10.01")  # ROUND_HALF_UP
    assert money("10.004") == Decimal("10.00")
    assert money(10) == Decimal("10.00")


def test_create_and_buy_then_sell_reconciles(account) -> None:
    eng, account_id = account

    async def scenario() -> None:
        async with eng.begin() as conn:
            engine_ = PaperTradeEngine(conn)
            # Buy 10 AAPL at 150.00 with 1.00 fee: debit 1501.00
            result = await engine_.place_order(
                account_id, "AAPL", "BUY", "10", "150.00", "1.00",
                thesis_note="Demo buy", mode=ExecutionMode.PAPER,
            )
            assert result["cash_balance"] == Decimal("8499.00")
            assert result["trade_count"] == 1
            assert result["positions"][0]["quantity"] == Decimal(10)
            assert result["positions"][0]["avg_entry_price"] == Decimal("150.00")

            # Buy 10 more AAPL at 160.00: avg = (1500+1600)/20 = 155.00
            await engine_.place_order(
                account_id, "AAPL", "BUY", "10", "160.00", "1.00",
                mode=ExecutionMode.PAPER,
            )
            summary = await engine_.summary(account_id, "AAPL")
            assert summary["positions"][0]["quantity"] == Decimal(20)
            assert summary["positions"][0]["avg_entry_price"] == Decimal("155.00")
            assert summary["cash_balance"] == Decimal("6898.00")

            # Sell 5 AAPL at 170.00: credit 850 - 1 fee
            await engine_.place_order(
                account_id, "AAPL", "SELL", "5", "170.00", "1.00",
                mode=ExecutionMode.PAPER,
            )
            summary = await engine_.summary(account_id, "AAPL")
            assert summary["positions"][0]["quantity"] == Decimal(15)
            assert summary["trade_count"] == 3

    _run(scenario())


def test_sell_without_position_rejected(account) -> None:
    eng, account_id = account

    async def scenario() -> None:
        async with eng.begin() as conn:
            engine_ = PaperTradeEngine(conn)
            with pytest.raises(InsufficientFunds):
                await engine_.place_order(
                    account_id, "AAPL", "SELL", "1", "100.00", "0.00",
                    mode=ExecutionMode.PAPER,
                )

    _run(scenario())


def test_insufficient_funds_rejected(account) -> None:
    eng, account_id = account

    async def scenario() -> None:
        async with eng.begin() as conn:
            engine_ = PaperTradeEngine(conn)
            with pytest.raises(InsufficientFunds):
                await engine_.place_order(
                    account_id, "AAPL", "BUY", "100000", "1000.00", "0.00",
                    mode=ExecutionMode.PAPER,
                )

    _run(scenario())


def test_live_mode_blocked(account) -> None:
    eng, account_id = account

    async def scenario() -> None:
        async with eng.begin() as conn:
            engine_ = PaperTradeEngine(conn)
            with pytest.raises(LiveOrderBlocked):
                await engine_.place_order(
                    account_id, "AAPL", "BUY", "1", "100.00", "0.00",
                    mode=ExecutionMode.LIVE,
                )

    _run(scenario())


def test_summary_unknown_account_raises(engine: AsyncEngine) -> None:
    async def scenario() -> None:
        async with engine.begin() as conn:
            engine_ = PaperTradeEngine(conn)
            with pytest.raises(PaperAccountNotFound):
                await engine_.summary(uuid.uuid4())

    _run(scenario())
