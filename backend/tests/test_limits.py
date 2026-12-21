from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.rate_limit import Window
from app.main import create_app


def test_window_expiry_and_capacity() -> None:
    now = 0.0
    window = Window(2, capacity=2, clock=lambda: now)
    assert window.retry_after("first") == 0
    now = 1.5
    assert window.retry_after("first") == 0
    assert window.retry_after("second") == 0
    assert window.retry_after("first") == 59
    assert window.retry_after("third") > 0
    now = 60
    assert window.retry_after("first") == 0
    assert window.retry_after("first") == 2
    now = 62
    assert window.retry_after("third") == 0


def test_concurrent_requests() -> None:
    window = Window(4)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(window.retry_after, ["one"] * 32))
    assert results.count(0) == 4


def test_ip_limit_before_validation() -> None:
    origin = "https://example.org"
    app = create_app(
        Settings(database_url="", auth_ip_per_minute=1, cors_origins=[origin])
    )
    with TestClient(app) as client:
        assert client.post("/api/v1/auth/login", json={}).status_code == 422
        result = client.post(
            "/api/v1/auth/refresh",
            json={},
            headers={"Origin": origin, "X-Forwarded-For": "192.0.2.1"},
        )
        assert result.status_code == 429
        assert result.headers["access-control-allow-origin"] == origin
        assert "Retry-After" in result.headers["access-control-expose-headers"]
        assert 1 <= int(result.headers["retry-after"]) <= 60
        assert result.headers["cache-control"] == "no-store"
        assert result.json()["request_id"] == result.headers["x-request-id"]
        assert client.get("/readyz").status_code == 200
        assert (
            client.options(
                "/api/v1/auth/login",
                headers={"Origin": origin, "Access-Control-Request-Method": "POST"},
            ).status_code
            == 200
        )
