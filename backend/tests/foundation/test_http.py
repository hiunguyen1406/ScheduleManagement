"""Mẫu router chỉ dành cho test. Không import vào app/main.py."""
import json

import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.dependencies import CurrentUser, get_current_user
from app.main import app
from app.services.utility.errors import AppError, error_responses

PREFIX = "/api/v1"
PATH = PREFIX + "/_test/groups/{group_id}"
URL = PATH.format(group_id=10)
ORIGIN = "http://localhost:5173"


class SampleGroup(BaseModel):
    group_id: int = Field(json_schema_extra={"x-erd-column": "Groups.MaNhom"})
    user_id: int


def mount_sample(api):
    sample = APIRouter()

    @sample.get(
        "/_test/groups/{group_id}",
        tags=["Groups"],
        operation_id="getGroupDetail",
        response_model=SampleGroup,
        status_code=200,
        responses=error_responses(401, 403, 404, 422),
        openapi_extra={"x-task-service": ["TSK-07"], "x-use-case": ["1.4.7"]},
    )
    def group_detail(group_id: int, user: CurrentUser = Depends(get_current_user)):
        return SampleGroup(group_id=group_id, user_id=user.user_id)

    @sample.get("/_test/errors/{status}", include_in_schema=False)
    def simulate(status: int):
        if status == 500:
            raise RuntimeError("fixture")
        raise AppError(status)

    api.include_router(sample, prefix=settings.API_PREFIX)


@pytest.fixture(autouse=True)
def sample_router(api):
    mount_sample(api)


def test_auth_override_is_scoped(api, client):
    for headers in [{}, {"Authorization": "Bearer arbitrary"}]:
        response = client.get(URL, headers=headers)
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"
        assert response.json()["code"] == "UNAUTHORIZED"
    try:
        api.dependency_overrides[get_current_user] = lambda: CurrentUser(user_id=102)
        result = client.get(URL)
        assert result.status_code == 200
        assert result.json() == {"group_id": 10, "user_id": 102}
        invalid = client.get(PATH.format(group_id="abc"))
        assert invalid.status_code == 422
        assert invalid.json()["code"] == "VALIDATION_ERROR"
    finally:
        api.dependency_overrides.pop(get_current_user, None)
    assert client.get(URL).status_code == 401


@pytest.mark.parametrize("method", ["GET", "POST", "PUT", "DELETE"])
def test_preflight(client, method):
    response = client.options(URL, headers={
        "Origin": ORIGIN,
        "Access-Control-Request-Method": method,
        "Access-Control-Request-Headers": "authorization,content-type",
    })
    assert 200 <= response.status_code < 300
    assert response.headers["access-control-allow-origin"] == ORIGIN
    assert method in response.headers["access-control-allow-methods"]
    headers = response.headers["access-control-allow-headers"].lower()
    assert "authorization" in headers and "content-type" in headers


@pytest.mark.parametrize("status", [403, 500])
def test_error_cors(client, status):
    response = client.get(f"{PREFIX}/_test/errors/{status}", headers={"Origin": ORIGIN})
    assert response.status_code == status
    assert response.headers["access-control-allow-origin"] == ORIGIN


def test_disallowed_origin(client):
    response = client.options(URL, headers={
        "Origin": "http://localhost:5999", "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "authorization,content-type",
    })
    assert "access-control-allow-origin" not in response.headers


def test_openapi(client):
    spec = client.get("/openapi.json").json()
    op = spec["paths"][PATH]["get"]
    assert op["operationId"] == "getGroupDetail" and op["tags"] == ["Groups"]
    assert op["x-task-service"] == ["TSK-07"]
    assert op["x-use-case"] == ["1.4.7"]
    assert op["security"] == [{"HTTPBearer": []}]
    assert spec["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"
    schemas = spec["components"]["schemas"]
    assert schemas["SampleGroup"]["properties"]["group_id"]["x-erd-column"] == "Groups.MaNhom"
    for status in ["200", "401", "403", "404", "422"]:
        schema = op["responses"][status]["content"]["application/json"]["schema"]
        assert schema["$ref"].endswith("/SampleGroup" if status == "200" else "/ErrorResponse")
    print(json.dumps(op, ensure_ascii=False))


def test_no_sample_in_real_app():
    with TestClient(app) as live:
        assert live.get(URL).status_code == 404
        assert not any("_test" in path for path in live.get("/openapi.json").json()["paths"])
