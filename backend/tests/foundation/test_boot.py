from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings
from app.main import app

ROOT = Path(__file__).resolve().parents[3]


def test_env_independent_of_working_directory(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.chdir(ROOT)
    first = Settings()
    monkeypatch.chdir(ROOT / "backend")
    assert Settings() == first
    assert first.API_PREFIX == "/api/v1"
    override = "postgresql+psycopg://localhost/override"
    monkeypatch.setenv("DATABASE_URL", override)
    assert Settings().DATABASE_URL.get_secret_value() == override


@pytest.mark.parametrize("url", [
    None,
    "sqlite:///PRIVATE",
    "postgresql+psycopg://a:PRIVATE@localhost:xyz/db",
    "postgresql+psycopg://a:PRIVATE@localhost:66668/db",
    "postgresql+psycopg://a:PRIVATE@localhost:0/db",
])
def test_reject_unsafe_database_url(monkeypatch, url):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    if url:
        monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None)
    assert "DATABASE_URL" in str(error.value)
    assert "PRIVATE" not in str(error.value)


def test_boot():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert "SwaggerUIBundle" in client.get("/docs").text
        schema = client.get("/openapi.json").json()
        assert schema["openapi"].startswith("3.1.")
        assert "/health" not in schema["paths"]
