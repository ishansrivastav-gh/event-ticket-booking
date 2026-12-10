"""Rate limiting on login, CORS policy and security headers."""
from fastapi.testclient import TestClient

from app.main import create_app


def test_login_is_rate_limited_per_client(client):
    statuses = [
        client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong-pass"}).status_code
        for _ in range(12)
    ]
    assert statuses[:10] == [401] * 10
    assert statuses[10] == 429
    last = client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong-pass"})
    assert last.json()["error"]["code"] == "RATE_LIMITED"


def test_rate_limit_does_not_affect_other_endpoints(client):
    for _ in range(15):
        client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong-pass"})
    assert client.get("/health").status_code == 200


def test_cors_allows_configured_origin_only():
    client = TestClient(create_app())
    allowed = client.options(
        "/api/events",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"
    blocked = client.options(
        "/api/events",
        headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in blocked.headers


def test_security_headers_are_present():
    response = TestClient(create_app()).get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"
