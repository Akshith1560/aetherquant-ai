import re
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from app.api.v1.auth import SessionUser, require_session
from app.core.config import Settings
from app.db.models import watchlist_items, watchlists

DEFAULT_LIST_NAME = "Default"
TICKER_RE = re.compile(r"^\^?[a-zA-Z0-9][a-zA-Z0-9.&-]{0,29}$")
DEMO_SYMBOLS = frozenset({"AERO", "NOVA", "ATLS", "LUMA", "ORBT", "VYRA"})


class WatchlistItem(BaseModel):
    ticker: str
    notes: str | None = None
    added_at: datetime | None = None


class WatchlistResponse(BaseModel):
    name: str = DEFAULT_LIST_NAME
    items: list[WatchlistItem]


class BookmarkEdit(BaseModel):
    notes: str | None = Field(default=None, max_length=500)


class WatchlistImportRequest(BaseModel):
    confirm_import: Literal[True]
    tickers: list[str] = Field(min_length=1, max_length=100)


class WatchlistImportResult(BaseModel):
    imported: list[str]
    skipped: list[str]
    total: int


def normalize_provider_symbol(raw: str) -> str:
    symbol = raw.strip().upper()
    if not TICKER_RE.match(symbol):
        raise HTTPException(422, f"Invalid ticker symbol: {raw!r}")
    if symbol in DEMO_SYMBOLS:
        raise HTTPException(
            422,
            f"Fictional demo symbol {symbol} cannot be synced to an account watchlist.",
        )
    return symbol


async def _get_or_create_watchlist_id(conn: AsyncConnection, user_id: UUID) -> UUID:
    existing = await conn.scalar(
        select(watchlists.c.id).where(
            watchlists.c.user_id == user_id,
            watchlists.c.name == DEFAULT_LIST_NAME,
        )
    )
    if existing is not None:
        return existing
    wl_id = uuid4()
    try:
        async with conn.begin_nested():
            await conn.execute(
                watchlists.insert().values(
                    id=wl_id, user_id=user_id, name=DEFAULT_LIST_NAME
                )
            )
        return wl_id
    except IntegrityError:
        found = await conn.scalar(
            select(watchlists.c.id).where(
                watchlists.c.user_id == user_id,
                watchlists.c.name == DEFAULT_LIST_NAME,
            )
        )
        assert found is not None
        return found


def router(config: Settings, db: AsyncEngine | None) -> APIRouter:
    routes = APIRouter(prefix="/api/v1/watchlist", tags=["Watchlist"])
    current_user = require_session(config, db)

    @routes.get("")
    async def list_watchlist(
        user: Annotated[SessionUser, Depends(current_user)],
    ) -> WatchlistResponse:
        assert db
        async with db.connect() as conn:
            wl_id = await conn.scalar(
                select(watchlists.c.id).where(
                    watchlists.c.user_id == user.id,
                    watchlists.c.name == DEFAULT_LIST_NAME,
                )
            )
            if wl_id is None:
                return WatchlistResponse(items=[])
            rows = (
                await conn.execute(
                    select(
                        watchlist_items.c.ticker,
                        watchlist_items.c.notes,
                        watchlist_items.c.added_at,
                    )
                    .where(watchlist_items.c.watchlist_id == wl_id)
                    .order_by(watchlist_items.c.ticker.asc())
                )
            ).all()
        return WatchlistResponse(
            items=[
                WatchlistItem(
                    ticker=row.ticker, notes=row.notes, added_at=row.added_at
                )
                for row in rows
            ]
        )

    @routes.put("/{ticker}")
    async def upsert_bookmark(
        user: Annotated[SessionUser, Depends(current_user)],
        ticker: Annotated[str, Path(min_length=1, max_length=32)],
        body: BookmarkEdit | None = None,
    ) -> WatchlistItem:
        assert db
        symbol = normalize_provider_symbol(ticker)
        notes = body.notes.strip() if body and body.notes is not None else None
        async with db.begin() as conn:
            wl_id = await _get_or_create_watchlist_id(conn, user.id)
            existing = (
                await conn.execute(
                    select(
                        watchlist_items.c.id,
                        watchlist_items.c.added_at,
                    ).where(
                        watchlist_items.c.watchlist_id == wl_id,
                        watchlist_items.c.ticker == symbol,
                    )
                )
            ).first()
            if existing is not None:
                await conn.execute(
                    watchlist_items.update()
                    .where(watchlist_items.c.id == existing.id)
                    .values(notes=notes)
                )
                added_at = existing.added_at
            else:
                item_id = uuid4()
                await conn.execute(
                    watchlist_items.insert().values(
                        id=item_id,
                        watchlist_id=wl_id,
                        ticker=symbol,
                        notes=notes,
                    )
                )
                added_at = await conn.scalar(
                    select(watchlist_items.c.added_at).where(
                        watchlist_items.c.id == item_id
                    )
                )
        return WatchlistItem(ticker=symbol, notes=notes, added_at=added_at)

    @routes.delete("/{ticker}", status_code=204)
    async def remove_bookmark(
        user: Annotated[SessionUser, Depends(current_user)],
        ticker: Annotated[str, Path(min_length=1, max_length=32)],
    ) -> Response:
        assert db
        symbol = normalize_provider_symbol(ticker)
        async with db.begin() as conn:
            wl_id = await conn.scalar(
                select(watchlists.c.id).where(
                    watchlists.c.user_id == user.id,
                    watchlists.c.name == DEFAULT_LIST_NAME,
                )
            )
            if wl_id is not None:
                await conn.execute(
                    watchlist_items.delete().where(
                        watchlist_items.c.watchlist_id == wl_id,
                        watchlist_items.c.ticker == symbol,
                    )
                )
        return Response(status_code=204)

    @routes.post("/import")
    async def import_local_symbols(
        user: Annotated[SessionUser, Depends(current_user)],
        body: WatchlistImportRequest,
    ) -> WatchlistImportResult:
        """Explicitly import device-local symbols after user opt-in confirmation."""
        assert db
        # Validate all symbols up front so demo/invalid symbols never cause partial imports.
        ordered_unique: list[str] = []
        seen: set[str] = set()
        for raw in body.tickers:
            sym = normalize_provider_symbol(raw)
            if sym not in seen:
                seen.add(sym)
                ordered_unique.append(sym)

        imported: list[str] = []
        skipped: list[str] = []
        async with db.begin() as conn:
            wl_id = await _get_or_create_watchlist_id(conn, user.id)
            existing_rows = (
                await conn.execute(
                    select(watchlist_items.c.ticker).where(
                        watchlist_items.c.watchlist_id == wl_id
                    )
                )
            ).scalars().all()
            existing_set = set(existing_rows)
            for sym in ordered_unique:
                if sym in existing_set:
                    skipped.append(sym)
                else:
                    await conn.execute(
                        watchlist_items.insert().values(
                            id=uuid4(),
                            watchlist_id=wl_id,
                            ticker=sym,
                            notes=None,
                        )
                    )
                    existing_set.add(sym)
                    imported.append(sym)
            total = len(existing_set)
        return WatchlistImportResult(imported=imported, skipped=skipped, total=total)

    return routes
