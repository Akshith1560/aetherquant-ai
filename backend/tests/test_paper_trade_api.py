"""V7.1 Section 12: paper-trading API contract.

Tests exercise the FastAPI routes through TestClient against a throwaway
SQLite database. Responses are validated against the canonical Pydantic
contracts; no endpoint calls the network or a live brokerage.
"""

import secrets
from pathlib import Path
from uuid import uuid4

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient

from alembic import command
from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    url = f"sqlite+aiosqlite:///{tmp_path}/api.db"
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("DIRECT_DATABASE_URL", "")
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    command.upgrade(cfg, "head")
    return TestClient(
        create_app(Settings(jwt_secret=secrets.token_hex(32))),
        raise_server_exceptions=True,
    )


def _headers() -> dict:
    return {"user_id": str(uuid4())}


def test_create_and_get_account(client: TestClient) -> None:
    user_id = str(uuid4())
    created = client.post("/api/v1/paper-trade/account", params={"user_id": user_id})
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["mode"] == "paper"
    assert body["cash_balance"] == "10000.00"
    assert body["initial_capital"] == "10000.00"
    assert body["account_id"]

    fetched = client.get("/api/v1/paper-trade/account", params={"user_id": user_id})
    assert fetched.status_code == 200
    assert fetched.json()["cash_balance"] == "10000.00"


def test_place_order_updates_cash_and_position(client: TestClient) -> None:
    user_id = str(uuid4())
    client.post("/api/v1/paper-trade/account", params={"user_id": user_id})

    placed = client.post(
        "/api/v1/paper-trade/orders",
        params={"user_id": user_id, "mode": "paper"},
        json={
            "ticker": "AAPL",
            "side": "BUY",
            "quantity": "10",
            "execution_price": "150.00",
            "fee": "1.00",
            "thesis_note": "Synthetic fixture only",
        },
    )
    assert placed.status_code == 200, placed.text
    body = placed.json()
    assert body["mode"] == "paper"
    assert body["ticker"] == "AAPL"
    assert body["side"] == "BUY"
    assert body["quantity"] == "10.00"
    assert body["execution_price"] == "150.00"
    assert body["cash_balance"] == "8499.00"
    assert body["trade_count"] == 1


def test_live_mode_rejected_by_api(client: TestClient) -> None:
    user_id = str(uuid4())
    client.post("/api/v1/paper-trade/account", params={"user_id": user_id})
    response = client.post(
        "/api/v1/paper-trade/orders",
        params={"user_id": user_id, "mode": "live"},
        json={
            "ticker": "AAPL",
            "side": "BUY",
            "quantity": "1",
            "execution_price": "100.00",
        },
    )
    assert response.status_code == 409, response.text
    assert "live" in response.json()["detail"].lower()


def test_portfolio_with_injected_marks(client: TestClient) -> None:
    user_id = str(uuid4())
    client.post("/api/v1/paper-trade/account", params={"user_id": user_id})
    client.post(
        "/api/v1/paper-trade/orders",
        params={"user_id": user_id, "mode": "paper"},
        json={"ticker": "AAPL", "side": "BUY", "quantity": "10", "execution_price": "150.00", "fee": "1.00"},
    )

    response = client.get(
        "/api/v1/paper-trade/portfolio",
        params=[("user_id", user_id), ("mark", "AAPL:170.00")],
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["mode"] == "paper"
    assert body["cash_balance"] == "8499.00"
    assert body["positions"][0]["unrealised_pnl"] == "200.00"
    assert body["positions"][0]["mark_price"] == "170.00"
    # total_value = cash + position market value = 8499 + 1700
    assert body["total_value"] == "10199.00"


def test_portfolio_missing_mark_falls_back_to_entry(client: TestClient) -> None:
    user_id = str(uuid4())
    client.post("/api/v1/paper-trade/account", params={"user_id": user_id})
    client.post(
        "/api/v1/paper-trade/orders",
        params={"user_id": user_id, "mode": "paper"},
        json={"ticker": "TCS.NS", "side": "BUY", "quantity": "2", "execution_price": "3000.00", "fee": "0.00"},
    )

    response = client.get(
        "/api/v1/paper-trade/portfolio",
        params=[("user_id", user_id)],
    )
    assert response.status_code == 200
    body = response.json()
    # No mark supplied => valued at average entry, zero unrealised PnL.
    # cash = 10000 - 6000 = 4000; market value = 2 * 3000 = 6000; total = 10000.
    assert body["positions"][0]["unrealised_pnl"] == "0.00"
    assert body["positions"][0]["mark_price"] == "3000.00"
    assert body["total_value"] == "10000.00"
