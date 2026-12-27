"""Canonical response contracts for V7.1 Section 12.

Every paper-trading / risk response is validated against these Pydantic v2
models so the API contract is explicit, stable, and synthetically testable with
zero live network calls.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

OrderSide = Literal["BUY", "SELL"]


class PlaceOrderRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    ticker: str = Field(min_length=1, max_length=32)
    side: OrderSide
    quantity: str = Field(pattern=r"^\d+(\.\d+)?$")
    execution_price: str = Field(pattern=r"^\d+(\.\d+)?$")
    fee: str = Field(default="0.00", pattern=r"^\d+(\.\d+)?$")
    thesis_note: str | None = Field(default=None, max_length=1000)


class PlaceOrderResponse(BaseModel):
    account_id: UUID
    ticker: str
    side: OrderSide
    quantity: Decimal
    execution_price: Decimal
    fee: Decimal
    cash_balance: Decimal
    realised_pnl: Decimal
    trade_count: int
    mode: Literal["paper"] = "paper"


class PositionSummary(BaseModel):
    ticker: str
    quantity: Decimal
    avg_entry_price: Decimal
    mark_price: Decimal
    market_value: Decimal
    unrealised_pnl: Decimal


class PortfolioResponse(BaseModel):
    account_id: UUID
    currency: str
    cash_balance: Decimal
    initial_capital: Decimal
    position_value: Decimal
    total_value: Decimal
    realised_pnl: Decimal
    unrealised_pnl: Decimal
    total_pnl: Decimal
    total_fees: Decimal
    return_pct: Decimal
    max_drawdown: Decimal
    max_drawdown_pct: Decimal
    trade_count: int
    positions: list[PositionSummary]
    mode: Literal["paper"] = "paper"


class AccountSummary(BaseModel):
    account_id: UUID
    user_id: UUID
    currency: str
    cash_balance: Decimal
    initial_capital: Decimal
    mode: Literal["paper"] = "paper"
