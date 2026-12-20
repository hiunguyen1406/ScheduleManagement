import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def api():
    instance = create_app()
    try:
        yield instance
    finally:
        instance.dependency_overrides.clear()


@pytest.fixture
def client(api):
    with TestClient(api) as test_client:
        yield test_client
