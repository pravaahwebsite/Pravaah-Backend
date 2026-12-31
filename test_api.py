from base64 import b64encode

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from src.fest.models import Settings
from src.utils.db import Base, database
from src.users.models import User


def test_flow(tmp_path, monkeypatch):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.setenv("ENABLE_LOCAL_PROTOTYPE_ORDERS", "1")
    engine = create_engine("sqlite:///" + str(tmp_path / "test.db"))
    Base.metadata.create_all(engine)
    session = sessionmaker(engine, expire_on_commit=False)
    with session() as db:
        db.add(
            Settings(
                data={
                    "room_capacity": {
                        "0": {"boys_single": 10},
                        "3": {"boys_single": 10},
                    }
                }
            )
        )
        db.commit()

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
    catalog = client.get("/api/accommodation/catalog").json()
    assert catalog["rates"]["boys"]["single"][2] == 1799
    assert catalog["rates"]["girls"]["single"][4] == 2599
    assert catalog["days"][0] == {
        "id": 0,
        "from": "Feb 5",
        "to": "Feb 6",
        "time": "9:00 AM",
    }
    booking = {
        "days": [0, 3],
        "category": "boys",
        "room_type": "single",
        "student_details": {
            "name": "Test Student",
            "email": "student@example.org",
            "phone": "9000000000",
            "college": "Example College",
        },
    }
    assert post("accommodation", **booking, quoted_amount=1).status_code == 422
    stay = post("accommodation", **booking).json()
    assert stay["day0"] and stay["day3"] and stay["quoted_amount"] == 1799
    assert stay["student_details"]["college"] == "Example College"
    assert client.get("/api/accommodation").json()["id"] == stay["id"]
    assert post("accommodation", **booking).json()["id"] == stay["id"]
    assert post("accommodation", **dict(booking, room_type="common")).status_code == 409
    proposal = b"%PDF-1.4 sponsor proposal"
    assert post(
        "sponsors",
        company="Test",
        name="Name",
        phone="123",
        email="test@example.org",
        message="Interested in sponsoring.",
        fileData=b64encode(proposal).decode(),
    ).is_success
    assert client.get("/api/admin/sponsors").status_code == 403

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
        db.query(User).update({"role": "superaccount"})
        db.commit()
    listing = client.get("/api/admin/sponsors", params={"limit": 1}).json()
    inquiry = listing[0]
    assert (
        inquiry["company"] == "Test"
        and inquiry["message"] == "Interested in sponsoring."
    )
    assert inquiry["has_attachment"] and "attachment" not in inquiry
    sponsor_url = f"/api/admin/sponsors/{inquiry['id']}"
    download = client.get(sponsor_url + "/file")
    assert (
        download.content == proposal
        and download.headers["content-type"] == "application/pdf"
    )
    for _ in range(2):
        assert client.put(sponsor_url + "/review").json()["status"] == "reviewed"
    assert client.get("/api/admin/sponsors").json()[0]["status"] == "reviewed"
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
