"""A small exchange directory plus nullable provider facts."""

import math
from difflib import SequenceMatcher

import yfinance as yf
from pydantic import BaseModel

DIRECTORY = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "NVDA": "NVIDIA",
    "GOOGL": "Alphabet Google",
    "TSLA": "Tesla",
    "AMZN": "Amazon",
    "META": "Meta Platforms",
    "IBM": "International Business Machines",
    "^GSPC": "S&P 500",
    "^IXIC": "NASDAQ Composite",
    "^NSEI": "NIFTY 50",
    "^BSESN": "BSE SENSEX",
    "TCS.NS": "Tata Consultancy Services",
    "RELIANCE.NS": "Reliance Industries",
    "INFY.NS": "Infosys",
    "HDFCBANK.NS": "HDFC Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "SBIN.NS": "State Bank of India",
    "TCS.BO": "Tata Consultancy Services",
    "RELIANCE.BO": "Reliance Industries",
    "INFY.BO": "Infosys",
    "HDFCBANK.BO": "HDFC Bank",
}


class Listing(BaseModel):
    symbol: str
    name: str


def search(query: str) -> list[Listing]:
    q = query.strip().casefold()
    if not q:
        return []

    def score(symbol: str) -> float:
        name = DIRECTORY[symbol].casefold()
        code = symbol.casefold()
        if code == q:
            return 4
        if code.startswith(q):
            return 3
        if q in name:
            return 2
        if len(q) < 4:
            return 0
        return max(
            SequenceMatcher(None, q, word).ratio()
            for word in [name, code, *name.split()]
        )

    return [
        Listing(symbol=s, name=DIRECTORY[s])
        for s in sorted(DIRECTORY, key=score, reverse=True)
        if score(s) >= 0.78
    ][:10]


class Facts(BaseModel):
    name: str
    currency: str | None
    sector: str | None
    market_cap: float | None
    trailing_pe: float | None
    return_on_equity: float | None
    year_low: float | None
    year_high: float | None


def facts(symbol: str) -> Facts:
    data = yf.Ticker(symbol).get_info()

    def number(field: str) -> float | None:
        value = data.get(field)
        return (
            float(value)
            if type(value) in (float, int) and math.isfinite(value)
            else None
        )

    if not data.get("longName") and not data.get("shortName"):
        raise ValueError("Missing listing")
    return Facts(
        name=data.get("longName") or data["shortName"],
        currency=data.get("currency"),
        sector=data.get("sector"),
        market_cap=number("marketCap"),
        trailing_pe=number("trailingPE"),
        return_on_equity=number("returnOnEquity"),
        year_low=number("fiftyTwoWeekLow"),
        year_high=number("fiftyTwoWeekHigh"),
    )
