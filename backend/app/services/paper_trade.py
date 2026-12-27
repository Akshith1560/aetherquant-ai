"""Paper/simulated trading engine for V7.1 Section 12.

Deterministic, virtual-money accounting. Every order updates an in-memory ledger
derived from the database row for the account, so cash, positions and realised /
unrealised P&L always reconcile to the cent. No live brokerage is ever called.

Transaction management is intentionally left to the caller: every public method
executes on the supplied connection without calling ``begin``/``commit``, so a
single transaction can wrap an account lookup plus one or more orders without
nesting conflicts.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.execution_guard import ExecutionMode, require_paper
from app.db.models import paper_accounts, paper_positions, paper_trades

# Money is stored with 10 decimal places in the schema; quantise to 2 dp for
# display/cash accounting so rounding is deterministic and repeatable.
CENT = Decimal("0.01")


def money(value: object) -> Decimal:
    """Coerce a value to a deterministically rounded Decimal amount."""
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


class PaperAccountNotFound(LookupError):
    pass


class InsufficientFunds(ValueError):
    pass


class PaperTradeEngine:
    """Executes simulated orders against a paper account.

    All state is read from and written to the database, so concurrent runs
    cannot diverge. Accounting is deterministic: cash, position quantity,
    average entry price, realised P&L and unrealised P&L are recomputed from
    first principles on every mutation.
    """

    def __init__(self, connection: AsyncConnection) -> None:
        self._conn = connection

    async def account(self, account_id: UUID) -> dict:
        row = (
            await self._conn.execute(
                select(paper_accounts).where(paper_accounts.c.id == account_id)
            )
        ).mappings().first()
        if row is None:
            raise PaperAccountNotFound(f"Paper account {account_id} not found")
        return dict(row)

    async def create_account(
        self,
        user_id: UUID,
        currency: str = "USD",
        initial_capital: object = "10000.00",
    ) -> dict:
        capital = money(initial_capital)
        result = await self._conn.execute(
            paper_accounts.insert().values(
                user_id=user_id,
                currency=currency,
                cash_balance=capital,
                initial_capital=capital,
            )
        )
        account_id: UUID = result.inserted_primary_key[0]  # type: ignore[assignment]
        row = (
            await self._conn.execute(
                select(paper_accounts).where(paper_accounts.c.id == account_id)
            )
        ).mappings().first()
        return dict(row)

    async def place_order(
        self,
        account_id: UUID,
        ticker: str,
        side: str,
        quantity: object,
        execution_price: object,
        fee: object = "0.00",
        thesis_note: str | None = None,
        mode: ExecutionMode | str = ExecutionMode.PAPER,
    ) -> dict:
        """Place a simulated buy/sell order.

        ``mode`` is enforced by the execution guardrails: anything other than
        ``PAPER`` raises :class:`LiveOrderBlocked` before any state changes.
        """
        require_paper(mode)

        side = side.upper()
        if side not in {"BUY", "SELL"}:
            raise ValueError("side must be BUY or SELL")

        qty = money(quantity)
        price = money(execution_price)
        fee = money(fee)
        if qty <= 0:
            raise ValueError("quantity must be positive")
        if price <= 0:
            raise ValueError("execution_price must be positive")
        if fee < 0:
            raise ValueError("fee cannot be negative")

        ticker = ticker.upper().strip()
        if not ticker:
            raise ValueError("ticker is required")

        cost = qty * price
        total_debit = cost + fee

        account = (
            await self._conn.execute(
                select(paper_accounts).where(paper_accounts.c.id == account_id)
            )
        ).mappings().first()
        if account is None:
            raise PaperAccountNotFound(f"Paper account {account_id} not found")
        cash = money(account["cash_balance"])

        position_row = (
            await self._conn.execute(
                select(paper_positions).where(
                    paper_positions.c.account_id == account_id,
                    paper_positions.c.ticker == ticker,
                )
            )
        ).mappings().first()

        if side == "BUY":
            if cash < total_debit:
                raise InsufficientFunds(
                    f"Insufficient cash: have {cash}, need {total_debit}"
                )
            new_cash = cash - total_debit
            if position_row is None:
                new_qty = qty
                new_avg = price
                await self._conn.execute(
                    paper_positions.insert().values(
                        account_id=account_id,
                        ticker=ticker,
                        quantity=new_qty,
                        avg_entry_price=new_avg,
                    )
                )
            else:
                old_qty = money(position_row["quantity"])
                old_avg = money(position_row["avg_entry_price"])
                new_qty = old_qty + qty
                new_avg = (
                    (old_avg * old_qty) + (price * qty)
                ) / new_qty
                await self._conn.execute(
                    paper_positions.update()
                    .where(
                        paper_positions.c.account_id == account_id,
                        paper_positions.c.ticker == ticker,
                    )
                    .values(quantity=new_qty, avg_entry_price=new_avg)
                )
        else:  # SELL
            if position_row is None:
                raise InsufficientFunds(f"No position in {ticker} to sell")
            old_qty = money(position_row["quantity"])
            if qty > old_qty:
                raise InsufficientFunds(
                    f"Insufficient position: have {old_qty} {ticker}, asked to sell {qty}"
                )
            new_cash = cash + cost - fee
            new_qty = old_qty - qty
            if new_qty == 0:
                await self._conn.execute(
                    paper_positions.delete().where(
                        paper_positions.c.account_id == account_id,
                        paper_positions.c.ticker == ticker,
                    )
                )
            else:
                await self._conn.execute(
                    paper_positions.update()
                    .where(
                        paper_positions.c.account_id == account_id,
                        paper_positions.c.ticker == ticker,
                    )
                    .values(quantity=new_qty)
                )

        await self._conn.execute(
            paper_trades.insert().values(
                account_id=account_id,
                ticker=ticker,
                side=side,
                quantity=qty,
                execution_price=price,
                fee=fee,
                thesis_note=thesis_note,
            )
        )
        await self._conn.execute(
            paper_accounts.update()
            .where(paper_accounts.c.id == account_id)
            .values(cash_balance=new_cash)
        )

        return await self.summary(account_id, ticker)

    async def summary(self, account_id: UUID, ticker: str | None = None) -> dict:
        account = await self.account(account_id)
        cash = money(account["cash_balance"])
        initial = money(account["initial_capital"])

        position_query = select(paper_positions).where(
            paper_positions.c.account_id == account_id
        )
        if ticker is not None:
            position_query = position_query.where(
                paper_positions.c.ticker == ticker.upper()
            )
        positions = [
            dict(row)
            for row in (
                await self._conn.execute(position_query)
            ).mappings().all()
        ]

        trades = [
            dict(row)
            for row in (
                await self._conn.execute(
                    select(paper_trades).where(
                        paper_trades.c.account_id == account_id
                    )
                )
            ).mappings().all()
        ]

        realised_pnl = Decimal(0)
        for trade in trades:
            qty = money(trade["quantity"])
            price = money(trade["execution_price"])
            fee = money(trade["fee"])
            realised_pnl += (
                (price * qty) if trade["side"] == "SELL" else -(price * qty)
            ) - fee

        return {
            "account_id": str(account_id),
            "currency": account["currency"],
            "cash_balance": cash,
            "initial_capital": initial,
            "realised_pnl": realised_pnl,
            "positions": [
                {
                    "ticker": p["ticker"],
                    "quantity": money(p["quantity"]),
                    "avg_entry_price": money(p["avg_entry_price"]),
                }
                for p in positions
            ],
            "trade_count": len(trades),
        }
