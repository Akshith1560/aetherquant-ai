import asyncio
import os
import secrets
from pathlib import Path
from uuid import uuid4

from alembic.config import Config
from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from alembic import command
from app.core.cache import Cache
from app.core.config import Settings
from app.main import create_app


def test_accounts(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    url = os.getenv("TEST_DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path}/test.db")
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("DIRECT_DATABASE_URL", "")
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    command.upgrade(cfg, "head")
    with TestClient(
        create_app(
            Settings(jwt_secret=secrets.token_hex(32), auth_identity_per_minute=4)
        )
    ) as client:
        assert client.get("/readyz").status_code == 200
        root = "/api/v1/auth/"
        body = {
            "email": f"{uuid4()}@example.com",
            "password": secrets.token_hex(16),
            "display_name": "Learner",
        }
        assert client.post(root + "register", json=body).status_code == 201
        assert client.post(root + "register", json=body).status_code == 409
        assert (
            client.post(
                root + "login", json={**body, "password": "incorrect-password"}
            ).status_code
            == 401
        )
        login = client.post(root + "login", json=body)
        assert login.status_code == 200
        limited = client.post(
            root + "login", json={**body, "email": body["email"].upper()}
        )
        assert limited.status_code == 429
        assert body["email"] not in limited.text
        assert int(limited.headers["Retry-After"]) > 0
        for kind, status in [("access_token", 401), ("refresh_token", 200)]:
            assert (
                client.post(
                    root + "refresh", json={"refresh_token": login.json()[kind]}
                ).status_code
                == status
            )


def test_cache() -> None:
    async def check() -> None:
        cache = Cache(os.getenv("TEST_REDIS_URL", ""))
        key = str(uuid4())
        await cache.set(key, "stored")
        if cache.remote:
            cache.local.clear()
        assert await cache.get(key) == "stored"
        await cache.close()

    asyncio.run(check())
