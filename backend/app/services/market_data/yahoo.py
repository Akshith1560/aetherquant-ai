from datetime import date
from time import sleep

import pandas as pd
import yfinance as yf
from pydantic import BaseModel, Field, ValidationError


class Bar(BaseModel):
    date: date
    open: float = Field(gt=0, allow_inf_nan=False)
    high: float = Field(gt=0, allow_inf_nan=False)
    low: float = Field(gt=0, allow_inf_nan=False)
    close: float = Field(gt=0, allow_inf_nan=False)
    volume: int = Field(ge=0)


class History(BaseModel):
    ticker: str
    currency: str | None
    exchange: str | None
    timezone: str | None
    bars: list[Bar] = Field(min_length=1)
    source: str = "Yahoo Finance via yfinance"
    adjusted: bool = True
    notice: str = "Daily data may be delayed. The last session can be incomplete. For education only."


class Unavailable(Exception):
    pass


def clean(frame: pd.DataFrame) -> list[Bar]:
    days = {}
    for stamp, row in frame.iterrows():
        try:
            bar = Bar(
                date=stamp.date(),
                open=row.Open,
                high=row.High,
                low=row.Low,
                close=row.Close,
                volume=row.Volume,
            )
        except (ValidationError, ValueError):
            continue
        if bar.low <= min(bar.open, bar.close) and bar.high >= max(bar.open, bar.close):
            days[bar.date] = bar
    return [days[d] for d in sorted(days)]


def fetch(symbol: str, period: str) -> History:
    for attempt in range(2):
        try:
            asset = yf.Ticker(symbol)
            frame = asset.history(
                period=period, interval="1d", auto_adjust=True, timeout=6
            )
            if frame.empty:
                raise Unavailable
            meta = asset.history_metadata
            return History(
                ticker=symbol,
                currency=meta.get("currency"),
                exchange=meta.get("exchangeName"),
                timezone=meta.get("exchangeTimezoneName"),
                bars=clean(frame),
            )
        except Exception as exc:
            if attempt:
                raise Unavailable from exc
            sleep(0.3)
    raise Unavailable
