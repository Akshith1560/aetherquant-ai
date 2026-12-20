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
