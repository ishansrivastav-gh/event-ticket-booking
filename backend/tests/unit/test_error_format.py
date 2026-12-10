"""Every error response must share one JSON shape: {"error": {"code", "message"}}."""
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.errors import AppError
from app.main import create_app


def _client() -> TestClient:
    app = create_app()

    class Payload(BaseModel):
        count: int

    @app.get("/_boom")
    def boom():
        raise AppError(409, "EVENT_CODE_EXISTS", "Event code already in use")

    @app.post("/_validate")
    def validate(payload: Payload):
        return payload

    return TestClient(app)


def test_app_error_uses_standard_shape():
    response = _client().get("/_boom")
    assert response.status_code == 409
    assert response.json() == {
        "error": {"code": "EVENT_CODE_EXISTS", "message": "Event code already in use"}
    }


def test_unknown_route_returns_not_found_shape():
    response = _client().get("/does-not-exist")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_validation_error_returns_422_with_details():
    response = _client().post("/_validate", json={"count": "abc"})
    assert response.status_code == 422
    body = response.json()["error"]
    assert body["code"] == "VALIDATION_ERROR"
    assert body["message"]
