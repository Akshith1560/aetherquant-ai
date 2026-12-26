import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select

from app.api.v1.auth import router
from app.api.v1.market import router as market_router
from app.api.v1.watchlist import router as watchlist_router
from app.core.cache import Cache
from app.core.config import Settings
from app.core.http import Problem, install
from app.db.models import sessions, users, watchlist_items, watchlists
from app.db.session import engine


class Health(BaseModel):
    status: Literal["ok"] = "ok"


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()

    db = engine(config.database_url) if config.database_url else None

    @asynccontextmanager
    async def lifespan(instance: FastAPI) -> AsyncIterator[None]:
        instance.state.cache = Cache(config.redis_url)
        try:
            yield
        finally:
            await instance.state.cache.close()
            if db is not None:
                await db.dispose()

    api = FastAPI(
        title="AetherQuant AI",
        version="0.3.0",
        lifespan=lifespan,
        responses={code: {"model": Problem} for code in (401, 409, 422, 429, 503)},
    )
    api.include_router(router(config, db))
    api.include_router(market_router)
    api.include_router(watchlist_router(config, db))
    install(api, config.auth_ip_per_minute)
    api.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        expose_headers=["X-Request-ID", "Retry-After"],
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @api.get("/readyz")
    async def readiness(response: Response) -> Health:
        """Guest mode needs no storage. Configured accounts require a usable users table."""
        response.headers["Cache-Control"] = "no-store"
        if db is not None:
            if len(config.jwt_secret.strip()) < 32:
                raise HTTPException(503, "Accounts unavailable")
            try:
                async with asyncio.timeout(2):
                    async with db.connect() as conn:
                        await conn.execute(select(users).limit(0))
                        await conn.execute(select(sessions).limit(0))
                        await conn.execute(select(watchlists).limit(0))
                        await conn.execute(select(watchlist_items).limit(0))
            except TimeoutError:
                raise HTTPException(503, "Storage timed out") from None
        return Health()

    @api.get("/healthz")
    @api.get("/health")
    def health() -> Health:
        """Process liveness only. Does not check external services."""
        return Health()

    return api


app = create_app()
