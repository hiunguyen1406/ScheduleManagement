import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.utility.errors import AppError

CODES = {
    400: "BAD_REQUEST", 401: "UNAUTHORIZED", 403: "FORBIDDEN_ROLE",
    404: "NOT_FOUND", 409: "CONFLICT", 422: "VALIDATION_ERROR",
    502: "GOOGLE_API_ERROR", 500: "INTERNAL_ERROR",
}


@pytest.fixture
def client():
    api = create_app()

    @api.get("/fixture/{status}")
    def simulate(status: int):
        if status == 500:
            raise RuntimeError("SELECT secret FROM Users; Bearer PRIVATE")
        if status == 401:
            raise HTTPException(401, detail="PRIVATE", headers={"WWW-Authenticate": "Bearer"})
        raise AppError(status)

    with TestClient(api, raise_server_exceptions=False) as http:
        yield http


@pytest.mark.parametrize("status", CODES)
def test_error_contract(client, status, caplog):
    path = {404: "/missing", 422: "/fixture/PRIVATE"}.get(status, f"/fixture/{status}")
    response = client.get(path)
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"code", "message"}
    assert body["code"] == CODES[status]
    assert isinstance(body["message"], str) and body["message"].strip()
    assert "PRIVATE" not in response.text + caplog.text
    assert "SELECT secret" not in response.text + caplog.text
    assert "Traceback" not in response.text
    if status == 401:
        assert response.headers["www-authenticate"] == "Bearer"
    print(status, body)


def test_framework_http_error(client):
    response = client.post("/fixture/400")
    assert response.status_code == 405
    assert response.json()["code"] == "BAD_REQUEST"
    assert "GET" in response.headers["allow"]
