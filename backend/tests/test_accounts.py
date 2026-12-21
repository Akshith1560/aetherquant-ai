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


def test_session_rotation(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    import httpx
    import jwt

    url = os.getenv("TEST_DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path}/rotation.db")
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("DIRECT_DATABASE_URL", "")
    command.upgrade(
        Config(str(Path(__file__).resolve().parents[1] / "alembic.ini")), "head"
    )
    key = secrets.token_hex(32)
    root = "/api/v1/auth/"
    with TestClient(
        create_app(Settings(jwt_secret=key, auth_identity_per_minute=20))
    ) as client:
        body = {
            "email": f"{uuid4()}@example.org",
            "password": secrets.token_hex(18),
            "display_name": "Reader",
        }
        first = client.post(root + "register", json=body).json()["refresh_token"]
        other = client.post(root + "login", json=body).json()["refresh_token"]
        gate = Barrier(2)

        def rotate(_: int) -> httpx.Response:
            gate.wait(timeout=10)
            return client.post(root + "refresh", json={"refresh_token": first})

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(rotate, range(2)))
        assert sorted(r.status_code for r in results) == [200, 401]
        next_token = next(
            r.json()["refresh_token"] for r in results if r.status_code == 200
        )

        access = next(r.json()["access_token"] for r in results if r.status_code == 200)
        headers = {"Authorization": "Bearer " + access}
        assert client.get(root + "me", headers=headers).json() == {
            "email": body["email"],
            "display_name": "Reader",
        }
        assert (
            client.get(
                root + "me", headers={"Authorization": "Bearer " + next_token}
            ).status_code
            == 401
        )
        assert client.get(root + "me").status_code == 401

        def decode(value: str) -> dict[str, object]:
            return jwt.decode(value, key, algorithms=["HS256"], issuer="aetherquant")

        assert decode(next_token)["exp"] == decode(first)["exp"]
        assert (
            client.post(root + "refresh", json={"refresh_token": first}).status_code
            == 401
        )
        expired = jwt.encode({**decode(next_token), "exp": 1}, key, algorithm="HS256")
        assert (
            client.post(root + "refresh", json={"refresh_token": expired}).status_code
            == 401
        )
        for _ in range(2):
            assert (
                client.post(root + "logout", json={"refresh_token": first}).status_code
                == 204
            )
        assert client.get(root + "me", headers=headers).status_code == 401
        assert (
            client.post(
                root + "refresh", json={"refresh_token": next_token}
            ).status_code
            == 401
        )
        assert (
            client.post(root + "refresh", json={"refresh_token": other}).status_code
            == 200
        )
