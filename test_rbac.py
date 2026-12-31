from base64 import b64encode
from importlib import import_module

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from src.fest.models import Log, Pass, Payment, Settings, Stay, UpiCredit
from src.users.controller.session import session
from src.users.models import User
from src.utils.db import Base, database


def test_staff_hierarchy(tmp_path, monkeypatch):
    monkeypatch.setattr(
        import_module("src.fest.router.review"), "DRIVE_ROOT_FOLDER_ID", None
    )
    engine = create_engine("sqlite:///" + str(tmp_path / "rbac.db"))
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine, expire_on_commit=False)

    def override():
        with sessions() as db:
            yield db

    monkeypatch.setitem(app.dependency_overrides, database, override)
    roles = {
        "buyer": "user",
        "campus": "user",
        "gate": "scanner",
        "admin": "admin",
        "lead": "superadmin",
        "organizer": "superaccount",
        "owner": "superaccount",
    }

    def email(name):
        if name == "campus":
            return "student@iitbbs.ac.in"
        return f"{name}@example.org"

    with sessions() as db:
        accounts = {
            name: User(
                username=name,
                email=email(name),
                name=name,
                role=role,
                is_primary=name == "owner",
            )
            for name, role in roles.items()
        }
        db.add_all(accounts.values())
        db.flush()
        payment = Payment(
            user_id=accounts["buyer"].id,
            reference="TEST-REFERENCE",
            amount=149,
            status="approved",
        )
        db.add(payment)
        db.flush()
        ticket = Pass(
            user_id=accounts["buyer"].id,
            payment_id=payment.id,
            pass_type="Day Pass",
            days=[1],
            events={"1": ["Fashion Show"]},
            participant={"name": "Test Delegate", "phone": "12345678"},
        )
        db.add(ticket)
        db.flush()
        db.add_all(
            [
                Log(
                    pass_id=ticket.id,
                    user_id=accounts["buyer"].id,
                    scanned_by=accounts["admin"].id,
                    type="entry",
                    day=1,
                ),
                Stay(
                    user_id=accounts["buyer"].id,
                    day1=True,
                    day2=False,
                    day3=False,
                    room="Room 1",
                    category="boys",
                    room_type="single",
                ),
                Settings(
                    data={
                        "room_capacity": {
                            "0": {"girls_common": 1},
                            "1": {"boys_single": 12, "girls_common": 0},
                        }
                    }
                ),
            ]
        )
        db.commit()
        tokens = {
            name: session(account)["access_token"] for name, account in accounts.items()
        }

    def headers(name):
        return {"Authorization": f"Bearer {tokens[name]}"}

    with TestClient(app) as client:

        def dashboard(name):
            return client.get("/api/admin/dashboard", headers=headers(name))

        def assign(actor, target, role):
            return client.put(
                "/api/admin/roles",
                headers=headers(actor),
                json={"email": email(target), "role": role},
            )

        def transfer(actor, target):
            return client.post(
                "/api/admin/roles/transfer-primary",
                headers=headers(actor),
                json={"email": email(target)},
            )

        assert dashboard("buyer").status_code == 403
        campus_stay = client.post(
            "/api/accommodation",
            headers=headers("campus"),
            json={"days": [0], "category": "girls", "room_type": "common"},
        )
        assert campus_stay.status_code == 403
        assert "IIT Bhubaneswar" in campus_stay.json()["detail"]
        assert (
            client.get("/api/accommodation", headers=headers("campus")).json() is None
        )
        assert dashboard("gate").json()["role"] == "scanner"
        for role in ("gate", "admin", "lead"):
            assert not dashboard(role).json()["can_review_sponsors"]
            assert (
                client.get("/api/admin/sponsors", headers=headers(role)).status_code
                == 403
            )
            assert (
                client.get(
                    "/api/admin/sponsors/example/file", headers=headers(role)
                ).status_code
                == 403
            )
            assert (
                client.put(
                    "/api/admin/sponsors/example/review", headers=headers(role)
                ).status_code
                == 403
            )
        for role in ("organizer", "owner"):
            assert dashboard(role).json()["can_review_sponsors"]
            assert (
                client.get("/api/admin/sponsors", headers=headers(role)).status_code
                == 200
            )
        unavailable = client.post(
            "/api/accommodation",
            headers=headers("admin"),
            json={"days": [0, 1], "category": "girls", "room_type": "common"},
        )
        assert (
            unavailable.status_code == 422 and "Day 1" in unavailable.json()["detail"]
        )
        stay = client.post(
            "/api/accommodation",
            headers=headers("admin"),
            json={"days": [0], "category": "girls", "room_type": "common"},
        )
        assert stay.status_code == 200
        stay_id = stay.json()["id"]
        assert stay.json()["status"] == "reserved"
        blocked = client.post(
            "/api/accommodation",
            headers=headers("owner"),
            json={"days": [0], "category": "girls", "room_type": "common"},
        )
        assert (
            blocked.status_code == 422 and "full on Day 0" in blocked.json()["detail"]
        )
        day_zero = client.get(
            "/api/admin/dashboard?stay_day=0", headers=headers("lead")
        ).json()
        assert day_zero["room_gauges"]["girls_common"]["requested"] == 1
        stay_records = "/api/admin/records/accommodation"
        assert client.get(stay_records, headers=headers("buyer")).status_code == 403
        assert client.get(stay_records, headers=headers("gate")).status_code == 403
        assert client.get(stay_records, headers=headers("admin")).status_code == 403
        records = client.get(stay_records, params={"day": 0}, headers=headers("lead"))
        assert records.headers["cache-control"] == "no-store"
        assert records.json()["items"] == [
            {
                "id": stay_id,
                "name": "admin",
                "email": email("admin"),
                "phone": None,
                "college": None,
                "days": [0],
                "category": "girls",
                "room_type": "common",
                "room": None,
                "status": "reserved",
                "quoted_amount": 649,
            }
        ]
        assert (
            client.get(
                stay_records, params={"day": 2}, headers=headers("owner")
            ).json()["items"]
            == []
        )
        payment_id = stay.json()["payment_id"]
        utr = "123456789012"
        receipt = {
            "payment_id": payment_id,
            "upi_utr": utr,
            "upi_proof": b64encode(b"\x89PNG\r\n\x1a\nfixture").decode(),
        }
        assert (
            client.post(
                "/api/accommodation/payment", headers=headers("buyer"), json=receipt
            ).status_code
            == 404
        )
        assert (
            client.post(
                "/api/accommodation/payment", headers=headers("admin"), json=receipt
            ).json()["status"]
            == "pending"
        )
        assert (
            client.get("/api/admin/payments", headers=headers("lead")).json()[0][
                "pass_type"
            ]
            == "Accommodation"
        )
        approval = f"/api/admin/payments/{payment_id}"
        assert (
            client.post(
                approval,
                headers=headers("lead"),
                json={"approved": True, "amount": 649},
            ).status_code
            == 422
        )
        with sessions() as db:
            db.add(UpiCredit(utr=utr, amount=649))
            db.commit()
        assert (
            client.post(
                approval,
                headers=headers("lead"),
                json={"approved": True, "amount": 649},
            ).json()["status"]
            == "approved"
        )
        approved_stay = client.get(
            "/api/accommodation", headers=headers("admin")
        ).json()
        assert approved_stay["status"] == "approved" and approved_stay["room"] is None
        history = client.get(
            "/api/admin/payments/history", headers=headers("lead")
        ).json()
        assert history["items"][0]["pass_type"] == "Accommodation"
        assigned_report = client.get(
            "/api/admin/dashboard?stay_day=0", headers=headers("lead")
        ).json()
        assert assigned_report["assigned_rooms"] == 1
        assert assigned_report["room_gauges"]["girls_common"]["assigned"] == 1
        assert "inside" not in dashboard("gate").json()
        assert dashboard("admin").json()["assignable_roles"] == []
        assert "confirmed_payments" not in dashboard("lead").json()
        assert "confirmed_payments" in dashboard("owner").json()
        report = client.get(
            "/api/admin/dashboard?day=1&stay_day=1", headers=headers("lead")
        ).json()
        assert report["peak_inside"] == 1 and report["scan_count"] == 1
        assert report["entries"] == 1 and report["exits"] == 0
        assert report["pass_types"]["Day Pass"] == 1
        assert report["events"]["Fashion Show"] == 1
        assert report["stay_requests"] == report["assigned_rooms"] == 1
        assert report["room_gauges"]["boys_single"] == {
            "day": 1,
            "requested": 1,
            "assigned": 1,
            "capacity": 12,
        }
        assert report["room_gauges"]["girls_common"]["capacity"] == 0
        assert report["room_gauges"]["girls_single"]["capacity"] is None
        assert dashboard("lead").json()["room_gauges"]["boys_single"]["day"] == 1
        assert (
            client.get(
                "/api/admin/dashboard?stay_day=2", headers=headers("lead")
            ).json()["room_gauges"]["boys_single"]["assigned"]
            == 0
        )
        assert (
            client.get(
                "/api/admin/records/passes", headers=headers("admin")
            ).status_code
            == 403
        )
        assert (
            client.get("/api/admin/records/passes", headers=headers("lead")).json()[
                "items"
            ][0]["name"]
            == "Test Delegate"
        )
        assert (
            client.get(
                "/api/admin/records/scans?day=1", headers=headers("admin")
            ).json()["items"][0]["type"]
            == "entry"
        )
        assert (
            client.get("/api/admin/dashboard?day=2", headers=headers("lead")).json()[
                "confirmed_passes"
            ]
            == 0
        )
        search = "/api/admin/participants"
        assert (
            client.get(
                search, params={"q": "12345678"}, headers=headers("gate")
            ).status_code
            == 403
        )
        found = client.get(
            search, params={"q": "12345678"}, headers=headers("admin")
        ).json()
        assert found == [
            {
                "name": "Test Delegate",
                "pass_type": "Day Pass",
                "days": [1],
                "status": "approved",
            }
        ]
        assert assign("admin", "buyer", "admin").status_code == 403
        assert assign("lead", "buyer", "superadmin").status_code == 403
        assert assign("lead", "buyer", "admin").status_code == 200
        assert (
            dashboard("buyer").status_code == 200
        )  # Role changes apply to existing tokens.
        assert assign("organizer", "owner", "user").status_code == 403
        assert assign("organizer", "buyer", "superaccount").status_code == 403
        assert assign("organizer", "buyer", "superadmin").status_code == 200
        assert assign("owner", "buyer", "superaccount").status_code == 200
        assert transfer("organizer", "buyer").status_code == 403
        assert transfer("owner", "admin").status_code == 422
        assert transfer("owner", "owner").status_code == 422
        assert transfer("owner", "organizer").status_code == 200
        assert dashboard("organizer").json()["is_primary"] is True
        assert dashboard("owner").json()["is_primary"] is False
        assert transfer("owner", "buyer").status_code == 403
    engine.dispose()
