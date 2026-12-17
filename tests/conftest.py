import pytest
from fastapi.testclient import TestClient
from fieldflow import database
from fieldflow.app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()
    with TestClient(app) as c:
        yield c


def login(c, name="manager"):
    r = c.post("/api/login", json={"username": name, "password": "FieldFlow123!"})
    assert r.status_code == 200
    return r.json()["user"]
