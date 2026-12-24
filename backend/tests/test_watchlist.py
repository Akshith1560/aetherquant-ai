import os
import secrets
from pathlib import Path
from uuid import uuid4

from alembic.config import Config
from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from alembic import command
from app.core.config import Settings
from app.main import create_app


def _register(client: TestClient, name: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{uuid4()}@example.com",
            "password": secrets.token_hex(16),
            "display_name": name,
        },
    )
    assert resp.status_code == 201
    return resp.json()


def test_watchlist_isolation_idempotency_and_demo_guard(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    url = os.getenv("TEST_DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path}/wl.db")
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("DIRECT_DATABASE_URL", "")
    command.upgrade(
        Config(str(Path(__file__).resolve().parents[1] / "alembic.ini")), "head"
    )
    with TestClient(
        create_app(Settings(jwt_secret=secrets.token_hex(32), auth_identity_per_minute=20))
    ) as client:
        # Unauthenticated requests are rejected.
        assert client.get("/api/v1/watchlist").status_code == 401
        assert client.put("/api/v1/watchlist/AAPL").status_code == 401

        tokens_a = _register(client, "Alice")
        tokens_b = _register(client, "Bob")
        headers_a = {"Authorization": f"Bearer {tokens_a['access_token']}"}
        headers_b = {"Authorization": f"Bearer {tokens_b['access_token']}"}

        # Empty by default.
        assert client.get("/api/v1/watchlist", headers=headers_a).json() == {
            "name": "Default",
            "items": [],
        }

        # Idempotent bookmark creation and note update.
        put1 = client.put(
            "/api/v1/watchlist/tcs.ns",
            headers=headers_a,
            json={"notes": "IT bellwether"},
        )
        assert put1.status_code == 200
        assert put1.json()["ticker"] == "TCS.NS"
        assert put1.json()["notes"] == "IT bellwether"

        put2 = client.put(
            "/api/v1/watchlist/TCS.NS",
            headers=headers_a,
            json={"notes": "Updated thesis"},
        )
        assert put2.status_code == 200
        assert put2.json()["notes"] == "Updated thesis"

        items_a = client.get("/api/v1/watchlist", headers=headers_a).json()["items"]
        assert [i["ticker"] for i in items_a] == ["TCS.NS"]
        assert items_a[0]["notes"] == "Updated thesis"

        # Ownership isolation: Bob cannot see or delete Alice's symbols.
        assert client.get("/api/v1/watchlist", headers=headers_b).json()["items"] == []
        assert client.delete("/api/v1/watchlist/TCS.NS", headers=headers_b).status_code == 204
        assert [
            i["ticker"]
            for i in client.get("/api/v1/watchlist", headers=headers_a).json()["items"]
        ] == ["TCS.NS"]

        # Demo symbols are strictly rejected on both single upsert and import.
        assert client.put("/api/v1/watchlist/AERO", headers=headers_a).status_code == 422
        assert (
            client.post(
                "/api/v1/watchlist/import",
                headers=headers_a,
                json={"confirm_import": True, "tickers": ["AAPL", "NOVA"]},
            ).status_code
            == 422
        )
        # No partial import occurred when a demo symbol was present.
        assert [
            i["ticker"]
            for i in client.get("/api/v1/watchlist", headers=headers_a).json()["items"]
        ] == ["TCS.NS"]

        # Explicit opt-in import requires confirm_import=True.
        assert (
            client.post(
                "/api/v1/watchlist/import",
                headers=headers_a,
                json={"confirm_import": False, "tickers": ["AAPL"]},
            ).status_code
            == 422
        )

        # Valid opt-in import deduplicates and skips existing symbols idempotently.
        imp = client.post(
            "/api/v1/watchlist/import",
            headers=headers_a,
            json={
                "confirm_import": True,
                "tickers": ["tcs.ns", "aapl", "AAPL", "^NSEI"],
            },
        )
        assert imp.status_code == 200
        assert imp.json() == {
            "imported": ["AAPL", "^NSEI"],
            "skipped": ["TCS.NS"],
            "total": 3,
        }

        # Idempotent deletion for Alice.
        assert client.delete("/api/v1/watchlist/AAPL", headers=headers_a).status_code == 204
        assert client.delete("/api/v1/watchlist/AAPL", headers=headers_a).status_code == 204
        assert [
            i["ticker"]
            for i in client.get("/api/v1/watchlist", headers=headers_a).json()["items"]
        ] == ["TCS.NS", "^NSEI"]

        # Logout revokes session immediately for watchlist endpoints too.
        assert (
            client.post(
                "/api/v1/auth/logout",
                json={"refresh_token": tokens_a["refresh_token"]},
            ).status_code
            == 204
        )
        assert client.get("/api/v1/watchlist", headers=headers_a).status_code == 401


def test_watchlist_error_redaction_and_no_store_headers() -> None:
    import asyncio

    from fastapi.testclient import TestClient

    from app.core.config import Settings
    from app.db.models import metadata
    from app.db.session import engine
    from app.main import create_app

    url = "sqlite+aiosqlite:///./test_wl_headers.db"

    async def init_db() -> None:
        eng = engine(url)
        async with eng.begin() as conn:
            await conn.run_sync(metadata.drop_all)
            await conn.run_sync(metadata.create_all)
        await eng.dispose()

    asyncio.run(init_db())
    try:
        app = create_app(Settings(database_url=url, jwt_secret="x" * 32))
        with TestClient(app) as client:
            reg = client.post(
                "/api/v1/auth/register",
                json={
                    "email": "privacy@example.com",
                    "password": "StrongPassword123!",
                    "display_name": "Privacy User",
                },
            )
            assert reg.status_code == 201
            token = reg.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            get_wl = client.get("/api/v1/watchlist", headers=headers)
            assert get_wl.status_code == 200
            assert get_wl.headers["cache-control"] == "no-store"

            secret_probe = "bad$ticker!secret123"
            bad = client.put(f"/api/v1/watchlist/{secret_probe}", headers=headers, json={})
            assert bad.status_code == 422
            assert secret_probe not in bad.text
    finally:
        import os
        if os.path.exists("./test_wl_headers.db"):
            os.remove("./test_wl_headers.db")
