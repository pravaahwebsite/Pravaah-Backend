import base64
import hashlib
import hmac
import json
from contextlib import contextmanager
from importlib import import_module
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from src.fest import archive_payment_proofs, razorpay
from src.fest.models import UpiCredit
from src.users.controller.session import session
from src.users.models import User
from src.utils.db import Base, database


def test_checkout(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + str(tmp_path / "checkout.db"))
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine, expire_on_commit=False)

    def override():
        with sessions() as db:
            yield db

    monkeypatch.setitem(app.dependency_overrides, database, override)
    monkeypatch.setattr(archive_payment_proofs, "Session", sessions)
    monkeypatch.setattr(
        import_module("src.fest.router.review"), "DRIVE_ROOT_FOLDER_ID", "fake-root"
    )
    archive_attempts = []

    @contextmanager
    def drive_session():
        yield object(), object()

    def archive_receipt(_drive, _folder, payment):
        archive_attempts.append(payment.id)
        if len(archive_attempts) == 1:
            raise archive_payment_proofs.ArchiveUnavailable(
                "Drive temporarily unavailable."
            )
        return "drive-fixture-id"

    monkeypatch.setattr(archive_payment_proofs, "drive_session", drive_session)
    monkeypatch.setattr(
        archive_payment_proofs, "archive_destination", lambda *_: "folder"
    )
    monkeypatch.setattr(archive_payment_proofs, "archive_receipt", archive_receipt)
    monkeypatch.setenv("RAZORPAY_KEY_ID", "rzp_test_fixture")
    monkeypatch.setenv("RAZORPAY_KEY_SECRET", "test-checkout-key")
    monkeypatch.setenv("RAZORPAY_WEBHOOK_SECRET", "test-webhook-key")
    calls = []
    captured = {
        "id": "pay_test",
        "order_id": "order_test",
        "status": "captured",
        "amount": 54800,
        "currency": "INR",
    }

    def gateway(method, path, **kwargs):
        calls.append((method, path))
        if method == "POST":
            assert kwargs["json"]["amount"] == 54800
            return {"id": "order_test", "amount": 54800, "currency": "INR"}
        if path == "orders/order_test/payments":
            return {"items": [captured]}
        return captured

    monkeypatch.setattr(razorpay, "gateway_request", gateway)
    with sessions() as db:
        buyer = User(username="buyer", email="buyer@example.org", name="Buyer")
        student = User(
            username="student",
            email="student@iitbbs.ac.in",
            name="Student",
            firebase_uid="verified",
        )
        unverified = User(
            username="unverified", email="unverified@iitbbs.ac.in", name="Unverified"
        )
        primary = User(
            username="primary",
            email="primary@example.org",
            name="Primary",
            role="superaccount",
            is_primary=True,
        )
        scanner = User(
            username="scanner",
            email="scanner@example.org",
            name="Scanner",
            role="scanner",
        )
        lead = User(
            username="lead",
            email="lead@example.org",
            name="Lead",
            role="superadmin",
        )
        db.add_all([buyer, student, unverified, primary, scanner, lead])
        db.commit()
        buyer_token = session(buyer)["access_token"]
        student_token = session(student)["access_token"]
        unverified_token = session(unverified)["access_token"]
        primary_token = session(primary)["access_token"]
        scanner_token = session(scanner)["access_token"]
        lead_token = session(lead)["access_token"]
        unverified.role = "admin"
        db.commit()

    def headers(token):
        return {"Authorization": "Bearer " + token}

    def participant(name, email):
        return {"name": name, "email": email, "phone": "1234", "college": "College"}

    with TestClient(app) as client:
        buyer_headers = headers(buyer_token)
        catalog = client.get("/api/passes/catalog", headers=buyer_headers).json()
        assert catalog["passes"]["Day Pass"]["prices"]["0"] == 75
        assert catalog["passes"]["Fest Pass"]["price"] == 449
        assert catalog["max_participants"] == 10
        assert (
            client.get("/api/passes/catalog", headers=headers(unverified_token)).json()[
                "student"
            ]
            is False
        )
        selection = {
            "checkout_id": str(uuid4()),
            "pass_type": "Day Pass",
            "days": [0, 3],
            "participants": [
                participant("Buyer", "buyer@example.org"),
                participant("Guest", "guest@example.org"),
            ],
            "events": {"3": ["Solo Dance"]},
        }
        checkout = "/api/passes/checkout"
        assert (
            client.post(
                checkout,
                json=dict(selection, pass_type="Visitor Pass"),
                headers=buyer_headers,
            ).status_code
            == 422
        )
        for _ in range(2):
            created = client.post(checkout, json=selection, headers=buyer_headers)
            assert created.status_code == 201
            assert created.json()["order_id"] == "order_test"
        assert calls.count(("POST", "orders")) == 1
        pending = client.get("/api/passes", headers=buyer_headers).json()
        assert len(pending) == 2 and all(
            not item["ticket"]["qr"] and not item["events"] for item in pending
        )

        proof = dict(
            razorpay_order_id="order_test",
            razorpay_payment_id="pay_test",
            razorpay_signature="0" * 64,
        )
        verify_path = "/api/payments/verify"
        assert (
            client.post(verify_path, json=proof, headers=buyer_headers).status_code
            == 400
        )
        proof["razorpay_signature"] = hmac.new(
            b"test-checkout-key", b"order_test|pay_test", hashlib.sha256
        ).hexdigest()
        captured["amount"] = 1
        assert (
            client.post(verify_path, json=proof, headers=buyer_headers).status_code
            == 400
        )
        captured["amount"] = 54800
        captured["status"] = "authorized"
        assert (
            client.post(verify_path, json=proof, headers=buyer_headers).status_code
            == 409
        )
        check_path = "/api/payments/orders/order_test/check"
        assert (
            client.post(check_path, headers=headers(student_token)).status_code == 404
        )
        assert (
            client.post(check_path, headers=buyer_headers).json()["status"]
            == "awaiting_capture"
        )
        captured["status"] = "captured"
        assert (
            client.post(check_path, headers=buyer_headers).json()["status"]
            == "approved"
        )
        webhook = json.dumps(
            {"event": "payment.captured", "payload": {"payment": {"entity": captured}}}
        ).encode()
        signature = hmac.new(b"test-webhook-key", webhook, hashlib.sha256).hexdigest()
        assert (
            client.post(
                "/api/payments/webhook",
                content=webhook,
                headers={"X-Razorpay-Signature": signature},
            ).json()["status"]
            == "approved"
        )
        assert (
            client.post(verify_path, json=proof, headers=buyer_headers).json()["status"]
            == "approved"
        )
        confirmed = client.get("/api/passes", headers=buyer_headers).json()
        assert len({item["ticket"]["qr"] for item in confirmed}) == 2
        assert all(item["events"] == {"3": ["Solo Dance"]} for item in confirmed)
        assert {item["participant_name"] for item in confirmed} == {"Buyer", "Guest"}

        upi = dict(
            selection,
            checkout_id=str(uuid4()),
            upi_utr="123456780001",
            upi_proof=base64.b64encode(b"\x89PNG\r\n\x1a\nsynthetic").decode(),
        )
        submitted = client.post(checkout, json=upi, headers=buyer_headers)
        assert submitted.status_code == 201
        assert submitted.json()["status"] == "pending"
        payment_id = submitted.json()["payment_id"]
        pending_tickets = [
            item
            for item in client.get("/api/passes", headers=buyer_headers).json()
            if item["payment_method"] == "upi"
        ]
        assert len(pending_tickets) == 2
        assert all(
            item["status"] == "pending"
            and item["ticket"]["qr"] is None
            and not item["events"]
            for item in pending_tickets
        )
        upi["checkout_id"] = str(uuid4())
        assert client.post(checkout, json=upi, headers=buyer_headers).status_code == 409
        review = f"/api/admin/payments/{payment_id}"
        archive = review + "/archive"
        manager = headers(unverified_token)
        owner = headers(primary_token)
        scan_staff = headers(scanner_token)
        lead_staff = headers(lead_token)
        for denied in (buyer_headers, scan_staff):
            assert client.post(archive, headers=denied).status_code == 403
            assert client.get("/api/admin/payments", headers=denied).status_code == 403
            assert client.get(review + "/proof", headers=denied).status_code == 403
            assert (
                client.post(
                    review, headers=denied, json={"approved": True, "amount": 548}
                ).status_code
                == 403
            )
        assert client.get(review + "/proof", headers=manager).status_code == 200
        assert client.get(review + "/proof", headers=owner).status_code == 200
        assert client.post(archive, headers=owner).status_code == 404
        assert client.get(review + "/proof", headers=lead_staff).status_code == 200
        assert client.get("/api/admin/dashboard", headers=owner).json()[
            "can_review_payments"
        ]
        assert not client.get("/api/admin/dashboard", headers=scan_staff).json()[
            "can_review_payments"
        ]
        queue = client.get("/api/admin/payments", headers=manager).json()
        assert queue[0]["participant_count"] == 2
        assert "upi_proof" not in queue[0]["payment"]
        assert queue[0]["payment"]["verified_credit"] is None
        approval = {"approved": True, "amount": 548}
        assert client.post(review, headers=owner, json=approval).status_code == 422
        with sessions() as db:
            db.add(UpiCredit(utr=upi["upi_utr"], amount=1))
            db.commit()
        assert client.post(review, headers=owner, json=approval).status_code == 422
        with sessions() as db:
            assert db.get(UpiCredit, upi["upi_utr"]).amount == 1
            db.get(UpiCredit, upi["upi_utr"]).amount = 548
            db.commit()
        queue = client.get("/api/admin/payments", headers=manager).json()
        assert queue[0]["payment"]["verified_credit"] == 548
        assert (
            client.post(
                review, headers=manager, json={"approved": True, "amount": 1}
            ).status_code
            == 422
        )
        assert (
            client.post(
                review, headers=owner, json={"approved": True, "amount": 548}
            ).json()["status"]
            == "approved"
        )
        tickets = client.get("/api/passes", headers=buyer_headers).json()
        upi_tickets = [item for item in tickets if item["payment_method"] == "upi"]
        assert len({item["ticket"]["qr"] for item in upi_tickets}) == 2
        assert archive_attempts == [payment_id]
        assert all(item["events"] == {"3": ["Solo Dance"]} for item in upi_tickets)
        assert client.get("/api/admin/payments", headers=owner).json() == []
        history = "/api/admin/payments/history"
        assert client.get(history, headers=buyer_headers).status_code == 403
        first_page = client.get(history, headers=owner, params={"limit": 1}).json()
        assert first_page["has_more"] is False
        assert len(first_page["items"]) == 1
        receipt = first_page["items"][0]
        assert receipt["id"] == payment_id and receipt["has_screenshot"] is True
        assert (
            receipt["upi_utr"] == upi["upi_utr"] and receipt["participant_count"] == 2
        )
        assert "upi_proof" not in receipt
        assert receipt["upi_drive_file_id"] is None
        for _ in range(2):
            assert client.post(archive, headers=owner).json() == {
                "upi_drive_file_id": "drive-fixture-id"
            }
        assert archive_attempts == [payment_id, payment_id]
        assert (
            client.get(history, headers=owner).json()["items"][0]["upi_drive_file_id"]
            == "drive-fixture-id"
        )
        assert client.get(review + "/proof", headers=owner).content == base64.b64decode(
            upi["upi_proof"]
        )
        assert not client.get(history, headers=owner, params={"offset": 1}).json()[
            "items"
        ]
        assert (
            client.post(
                review, headers=manager, json={"approved": True, "amount": 548}
            ).status_code
            == 409
        )

        rejected = client.post(
            checkout,
            json=dict(upi, checkout_id=str(uuid4()), upi_utr="123456780002"),
            headers=buyer_headers,
        )
        assert rejected.status_code == 201
        rejected_id = rejected.json()["payment_id"]
        assert (
            client.post(
                f"/api/admin/payments/{rejected_id}",
                headers=lead_staff,
                json={"approved": False, "amount": 0},
            ).json()["status"]
            == "rejected"
        )
        rejected_tickets = [
            item
            for item in client.get("/api/passes", headers=buyer_headers).json()
            if item["status"] == "rejected"
        ]
        assert len(rejected_tickets) == 2
        assert all(
            item["ticket"]["qr"] is None and not item["events"]
            for item in rejected_tickets
        )

        free = dict(
            selection,
            checkout_id=str(uuid4()),
            days=[0],
            events={},
            participants=[participant("Student", "student@iitbbs.ac.in")],
        )
        free_result = client.post(checkout, json=free, headers=headers(student_token))
        assert free_result.status_code == 201
        assert (
            free_result.json()["status"] == "approved"
            and free_result.json()["amount"] == 0
        )
        free["checkout_id"] = str(uuid4())
        assert (
            client.post(checkout, json=free, headers=headers(student_token)).status_code
            == 409
        )
    engine.dispose()
