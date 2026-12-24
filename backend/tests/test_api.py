from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_health() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_origin_allowlist() -> None:
    origin = "https://example.org"
    with TestClient(create_app(Settings(cors_origins=[origin]))) as client:
        allowed = client.get("/health", headers={"Origin": origin})
        assert allowed.headers["access-control-allow-origin"] == origin
        blocked = client.get("/health", headers={"Origin": "https://example.net"})
        assert "access-control-allow-origin" not in blocked.headers


def test_guest_probes_and_validation() -> None:
    with TestClient(create_app(Settings(database_url=""))) as client:
        for path in ("/healthz", "/readyz"):
            assert client.get(path).json() == {"status": "ok"}
        invalid = client.post(
            "/api/v1/auth/login", json={"email": "private-input", "password": "short"}
        )
        assert invalid.status_code == 422
        assert "private-input" not in invalid.text and "short" not in invalid.text
        assert invalid.json()["code"] == "invalid_request"
        assert invalid.json()["request_id"] == invalid.headers["x-request-id"]
        assert invalid.headers["cache-control"] == "no-store"
        other = client.get("/missing")
        assert other.status_code == 404
        assert other.headers["x-request-id"] != invalid.headers["x-request-id"]


def test_missing_schema() -> None:
    with TestClient(
        create_app(Settings(database_url="sqlite+aiosqlite://", jwt_secret="a" * 32))
    ) as client:
        response = client.get("/readyz")
        assert response.status_code == 503
        assert response.json()["code"] == "storage_unavailable"
        assert "SELECT" not in response.text
        assert client.get("/healthz").status_code == 200


def test_security_headers_and_cors_content_type() -> None:
    origin = "https://example.org"
    with TestClient(create_app(Settings(cors_origins=[origin]))) as client:
        response = client.get("/health")
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["x-frame-options"] == "DENY"
        assert response.headers["referrer-policy"] == "no-referrer"
        preflight = client.options(
            "/api/v1/watchlist",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Authorization, Content-Type",
            },
        )
        assert preflight.status_code == 200
        allowed = preflight.headers.get("access-control-allow-headers", "").lower()
        assert "authorization" in allowed and "content-type" in allowed
