"""Deterministic risk and P&L accounting for V7.1 Section 12.

All figures are computed from first principles over the paper ledger using
``Decimal`` arithmetic, so the same inputs always produce identical outputs.
Prices are injected (never fetched live) so unit tests are fully offline and
deterministic.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from app.db.models import paper_accounts, paper_positions, paper_trades

CENT = Decimal("0.01")


def money(value: object) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def q(value: Decimal) -> Decimal:
    """Quantise a computed Decimal to 2dp so Pydantic serialises it stably."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


class RiskEngine:
    """Computes portfolio risk and P&L from a paper account + price snapshot.

    ``prices`` maps ticker -> current mark price. It is deliberately a parameter
    (not a network call) so accounting stays deterministic and offline.
    """

    def __init__(self, prices: dict[str, Decimal | str | float | int]) -> None:
        self._mark = {ticker.upper(): money(price) for ticker, price in prices.items()}

    def mark(self, ticker: str) -> Decimal | None:
        return self._mark.get(ticker.upper())

    async def portfolio(
        self, connection, account_id: UUID
    ) -> dict[str, object]:
        from sqlalchemy import select as _select

        account = (
            await connection.execute(
                _select(paper_accounts).where(paper_accounts.c.id == account_id)
            )
        ).mappings().first()
        if account is None:
            from app.services.paper_trade import PaperAccountNotFound

            raise PaperAccountNotFound(f"Paper account {account_id} not found")

        cash = money(account["cash_balance"])
        initial = money(account["initial_capital"])
        currency = account["currency"]

        positions = [
            dict(row)
            for row in (
                await connection.execute(
                    _select(paper_positions).where(
                        paper_positions.c.account_id == account_id
                    )
                )
            ).mappings().all()
        ]

        trades = [
            dict(row)
            for row in (
                await connection.execute(
                    _select(paper_trades).where(
                        paper_trades.c.account_id == account_id
                    )
                )
            ).mappings().all()
        ]

        position_value = Decimal(0)
        position_details = []
        for position in positions:
            ticker = position["ticker"]
            qty = money(position["quantity"])
            avg_entry = money(position["avg_entry_price"])
            mark = self.mark(ticker)
            if mark is None:
                # No mark available: value at average entry (conservative, stable).
                mark = avg_entry
            value = qty * mark
            unrealised = (mark - avg_entry) * qty
            position_value += q(value)
            position_details.append(
                {
                    "ticker": ticker,
                    "quantity": qty,
                    "avg_entry_price": avg_entry,
                    "mark_price": mark,
                    "market_value": q(value),
                    "unrealised_pnl": q(unrealised),
                }
            )

        realised_pnl = Decimal(0)
        total_fees = Decimal(0)
        for trade in trades:
            qty = money(trade["quantity"])
            price = money(trade["execution_price"])
            fee = money(trade["fee"])
            total_fees += fee
            if trade["side"] == "SELL":
                realised_pnl += price * qty - fee
            else:
                realised_pnl -= price * qty + fee
        realised_pnl = q(realised_pnl)

        total_value = q(cash + position_value)
        total_pnl = q(realised_pnl + sum(
            (d["unrealised_pnl"] for d in position_details), Decimal(0)
        ))
        return_pct = (
            q((total_value - initial) / initial * 100)
            if initial > 0
            else Decimal(0)
        )

        # Max drawdown approximated from trade equity: the largest peak-to-trough
        # drop in running cash+position value. Deterministic given the trade order.
        running = initial
        peak = initial
        max_drawdown = Decimal(0)
        for trade in trades:
            qty = money(trade["quantity"])
            price = money(trade["execution_price"])
            fee = money(trade["fee"])
            if trade["side"] == "SELL":
                running += price * qty - fee
            else:
                running -= price * qty + fee
            running = q(running)
            peak = max(peak, running)
            drawdown = peak - running
            max_drawdown = max(max_drawdown, drawdown)
        max_drawdown = q(max_drawdown)
        max_drawdown_pct = (
            q(max_drawdown / peak * 100) if peak > 0 else Decimal(0)
        )

        return {
            "account_id": str(account_id),
            "currency": currency,
            "cash_balance": q(cash),
            "initial_capital": q(initial),
            "position_value": q(position_value),
            "total_value": q(total_value),
            "realised_pnl": realised_pnl,
            "unrealised_pnl": q(total_pnl - realised_pnl),
            "total_pnl": total_pnl,
            "total_fees": q(total_fees),
            "return_pct": return_pct,
            "max_drawdown": max_drawdown,
            "max_drawdown_pct": max_drawdown_pct,
            "positions": position_details,
            "trade_count": len(trades),
        }
