import asyncio
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request
from starlette.concurrency import run_in_threadpool

from app.services.analysis.technical import snapshot
from app.services.market_data.reference import Facts, Listing, facts, search
from app.services.market_data.yahoo import History, Unavailable, fetch

router = APIRouter(prefix="/api/v1", tags=["Historical data"])


@router.get("/market/history/{ticker}")
async def history(
    request: Request,
    ticker: Annotated[str, Path(pattern=r"^\^?[a-zA-Z0-9][a-zA-Z0-9.&-]{0,29}$")],
    period: Annotated[
        Literal["1M", "3M", "6M", "1Y", "2Y", "5Y"], Query(alias="range")
    ] = "1Y",
    interval: Literal["1d"] = "1d",
) -> History:
    symbol = ticker.upper()
    cache = request.app.state.cache
    key = f"daily:v1:{symbol}:{period}"
    cached = await cache.get(key)
    if cached:
        return History.model_validate_json(cached)
    try:
        result = await run_in_threadpool(
            fetch, symbol, period.lower().replace("m", "mo")
        )
    except Unavailable:
        raise HTTPException(
            503, "No usable history. Check the symbol or try again later."
        ) from None
    await cache.set(key, result.model_dump_json())
    return result


@router.get("/analysis/{ticker}")
def analysis(data: Annotated[History, Depends(history)]) -> dict[str, object]:
    values = snapshot(data)
    change = values["period_change_pct"]
    summary = (
        "One session is insufficient to measure change."
        if change is None
        else f"Adjusted closing prices changed by {change:+.2f}% across {len(data.bars)} sessions. This describes the past and cannot predict the next close."
    )
    return {
        "ticker": data.ticker,
        "currency": data.currency,
        "as_of": data.bars[-1].date,
        "observations": len(data.bars),
        "metrics": values,
        "summary": summary,
        "notice": data.notice,
    }


@router.get("/market/search")
def directory(q: Annotated[str, Query(min_length=1, max_length=64)]) -> list[Listing]:
    """Curated India and US listing directory. Exact tickers also work on history."""
    return search(q)


@router.get("/market/facts/{ticker}")
async def profile(
    request: Request,
    ticker: Annotated[str, Path(pattern=r"^\^?[a-zA-Z0-9][a-zA-Z0-9.&-]{0,29}$")],
) -> Facts:
    symbol = ticker.upper()
    key = f"facts:v1:{symbol}"
    cache = request.app.state.cache
    cached = await cache.get(key)
    if cached:
        return Facts.model_validate_json(cached)
    try:
        result = await asyncio.wait_for(run_in_threadpool(facts, symbol), timeout=12)
    except (TimeoutError, ValueError, RuntimeError, OSError, KeyError, TypeError):
        raise HTTPException(503, "Company data unavailable.") from None
    await cache.set(key, result.model_dump_json())
    return result
