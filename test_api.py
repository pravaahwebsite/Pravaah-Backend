from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from src.utils.db import Base, database
from src.users.models import User


def test_flow(tmp_path, monkeypatch):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.setenv("ENABLE_LOCAL_PROTOTYPE_ORDERS", "1")
    engine = create_engine("sqlite:///" + str(tmp_path / "test.db"))
    Base.metadata.create_all(engine)
    session = sessionmaker(engine, expire_on_commit=False)

    def override():
        with session() as db:
            yield db

    app.dependency_overrides[database] = override
    client = TestClient(app)

    def post(path, **data):
        return client.post("/api/" + path, json=data)

    creds = dict(username="Test_1", password="long-test-password")
    signup = dict(**creds, name="Test", email="test@example.org")
    assert post("auth/register", **signup).status_code == 201
    assert post("auth/register", **signup).status_code == 409
    client.headers.update(
        {
            "Authorization": "Bearer "
            + post("auth/login", **creds).json()["access_token"]
        }
    )
    assert "password_hash" not in client.get("/api/me").json()
    client.put("/api/events", json={"name": "Chess"}).raise_for_status()
    assert post("teams/join").status_code == 404
    assert (
        post(
            "passes",
            days=[1],
            pass_type="Day Pass",
            reference="abc",
            events={"2": ["Dance"]},
        ).status_code
        == 422
    )
    assert post("accommodation", days=[1], roommates=["other"]).status_code == 422
    assert post("accommodation", days=[1, 3]).is_success
    assert post(
        "sponsors", company="Test", name="Name", phone="123", email="test@example.org"
    ).is_success

    def buy():
        return post(
            "passes",
            days=[1],
            pass_type="Day Pass",
            reference="abc",
            events={"1": ["Dance"]},
        ).json()["id"]

    path = "admin/payments/" + buy()
    approve = dict(approved=True, amount=250)
    assert post(path, **approve).status_code == 403
    assert client.get("/api/passes").json()[0]["ticket"]["qr"] is None
    assert client.get("/api/passes").json()[0]["events"] == {}
    with session() as db:
        db.query(User).update({"role": "admin"})
        db.commit()
    assert post(path, **approve).is_success
    paid_pass = client.get("/api/passes").json()[0]
    assert paid_pass["events"] == {"1": ["dance"]}
    qr = paid_pass["ticket"]["qr"]
    assert post("admin/payments/" + buy(), **approve).status_code == 409
    assert post("scan", qr=qr, action="entry", day=2).status_code == 403
    assert post("scan", qr=qr, action="entry", day=1).status_code == 200
    assert post("scan", qr=qr, action="event", day=1, event="Chess").status_code == 403
    assert post("scan", qr=qr, action="exit", day=1).status_code == 200
    for action, status in [
        ("entry", 200),
        ("entry", 409),
        ("event", 200),
        ("event", 409),
        ("exit", 200),
        ("entry", 200),
    ]:
        assert (
            post("scan", qr=qr, action=action, day=1, event="Dance").status_code
            == status
        )
    app.dependency_overrides.clear()
    engine.dispose()
