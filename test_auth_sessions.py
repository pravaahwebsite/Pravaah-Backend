import time

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from src.users.controller.current import decode_session
from src.utils.db import Base, database


def test_session_expiration_and_logout(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + str(tmp_path / "auth.db"))
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine)

    def override_database():
        with sessions() as db:
            yield db

    monkeypatch.setitem(app.dependency_overrides, database, override_database)
    monkeypatch.setattr(
        "src.users.controller.google.verify",
        lambda _: {
            "uid": "test-google",
            "email": "google@example.org",
            "exp": int(time.time()) + 3600,
        },
    )
    client = TestClient(app)

    def assert_logout(response):
        response.raise_for_status()
        token = response.json()["access_token"]
        assert (
            30 * 86400 - 5 <= decode_session(token)["exp"] - time.time() <= 30 * 86400
        )
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/api/me", headers=headers).status_code == 200
        assert client.post("/api/auth/logout", headers=headers).status_code == 200
        assert client.post("/api/auth/logout", headers=headers).status_code == 200
        assert client.get("/api/me", headers=headers).status_code == 401

    credentials = {"username": "passworduser", "password": "test-password-long"}
    client.post(
        "/api/auth/register",
        json={**credentials, "name": "Test User", "email": "password@example.org"},
    ).raise_for_status()
    assert_logout(client.post("/api/auth/login", json=credentials))

    google = {"id_token": "mock-firebase-token", "username": "googleuser"}
    assert_logout(client.post("/api/auth/google", json=google))
    assert client.post("/api/auth/google", json=google).status_code == 401
    assert (
        client.post(
            "/api/auth/google", json={**google, "id_token": "fresh-token"}
        ).status_code
        == 200
    )
