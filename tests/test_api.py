import base64
import os

import pytest
from app import app, db


def make_auth_header(username="admin", password="secret"):
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


@pytest.fixture(autouse=True)
def set_auth_env(monkeypatch):
    monkeypatch.setenv("APP_USER", "admin")
    monkeypatch.setenv("APP_PASS", "secret")


@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_api_unauthorized(client):
    rv = client.get("/api/users")
    assert rv.status_code == 401


def test_api_create_and_get_user(client):
    rv = client.post("/api/users", json={"name": "Alice"}, headers=make_auth_header())
    assert rv.status_code == 201
    data = rv.get_json()
    assert data["name"] == "Alice"

    user_id = data["id"]
    rv = client.get(f"/api/users/{user_id}", headers=make_auth_header())
    assert rv.status_code == 200
    assert rv.get_json()["name"] == "Alice"


def test_api_update_and_delete(client):
    rv = client.post("/api/users", json={"name": "Bob"}, headers=make_auth_header())
    user_id = rv.get_json()["id"]

    rv = client.put(
        f"/api/users/{user_id}", json={"name": "Bobby"}, headers=make_auth_header()
    )
    assert rv.status_code == 200
    assert rv.get_json()["name"] == "Bobby"

    rv = client.delete(f"/api/users/{user_id}", headers=make_auth_header())
    assert rv.status_code == 204

    rv = client.get(f"/api/users/{user_id}", headers=make_auth_header())
    assert rv.status_code == 404
