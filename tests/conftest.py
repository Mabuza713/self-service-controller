import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app

TEST_TOKEN = "test-token"


@pytest.fixture(autouse=True)
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "hosts.json"
    monkeypatch.setattr(storage, "DATA_FILE", path)
    return path


@pytest.fixture(autouse=True)
def phone_home_token(monkeypatch):
    monkeypatch.setenv("PHONE_HOME_TOKEN", TEST_TOKEN)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers():
    return {"Authorization": f"Bearer {TEST_TOKEN}"}
