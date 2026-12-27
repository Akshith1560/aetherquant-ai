from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.api.v1.auth import router
from app.api.v1.market import router as market_router
from app.api.v1.paper_trade import router as paper_trade_router
from app.core.cache import Cache
from app.core.config import Settings


class Health(BaseModel):
    status: Literal["ok"] = "ok"


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()

    @asynccontextmanager
    async def lifespan(instance: FastAPI) -> AsyncIterator[None]:
        instance.state.cache = Cache(config.redis_url)
        try:
            yield
        finally:
            await instance.state.cache.close()

    api = FastAPI(title="AetherQuant AI", version="0.2.0", lifespan=lifespan)
    api.include_router(router(config))
    api.include_router(market_router)
    api.include_router(paper_trade_router)
    api.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization"],
    )

    @api.get("/health")
    def health() -> Health:
        """Process liveness only. Does not check external services."""
        return Health()

    return api


app = create_app()
