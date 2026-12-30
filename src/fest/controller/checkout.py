from decimal import Decimal
from secrets import token_urlsafe

from fastapi import HTTPException

from src.users.models import User

from .. import razorpay
from ..models import Pass, Payment
from ..pass_catalog import EVENTS, PASSES, free_eligible
from .upi_proof import decode_proof


def checkout(body, user, db):
    policy = PASSES[body.pass_type]
    days = sorted(body.days)
    if "days" in policy and days != policy["days"]:
        raise HTTPException(422, "This pass has fixed days.")
    if any(day not in {str(d) for d in days} for day in body.events):
        raise HTTPException(422, "Choose events on covered days only.")
    if any(body.events.values()) and not policy["select_events"]:
        raise HTTPException(422, "This pass does not include event participation.")

    events = {}
    for key, selected in body.events.items():
        if not set(selected) <= set(EVENTS[int(key)]):
            raise HTTPException(422, "An event does not belong to its selected day.")
        if selected:
            events[key] = list(dict.fromkeys(selected))

    participants = [
        dict(person.model_dump(), email=person.email.lower())
        for person in body.participants
    ]
    student = free_eligible(user)
    upi = bool(body.upi_utr or body.upi_proof)
    if upi and (student or not body.upi_utr or not body.upi_proof):
        raise HTTPException(422, "Paid UPI orders require a UTR and screenshot.")
    if student:
        if body.pass_type == "Starnite Pass":
            raise HTTPException(422, "IITBBS students need no Starnite registration.")
        if len(participants) != 1 or participants[0]["email"] != user.email:
            raise HTTPException(
                422, "Use your own IITBBS email for a single free pass."
            )

    price = (
        policy["price"]
        if "price" in policy
        else sum(policy["prices"][day] for day in days)
    )
    amount = 0 if student else price * len(participants)
    checkout_id = str(body.checkout_id)
    db.query(User.id).filter(User.id == user.id).with_for_update().one()
    payment = db.query(Payment).filter_by(checkout_id=checkout_id).first()
    if payment:
        if payment.user_id != user.id:
            raise HTTPException(409, "Checkout ID already in use.")
        return checkout_result(payment)

    if upi and db.query(Payment.id).filter_by(upi_utr=body.upi_utr).first():
        raise HTTPException(409, "This UTR has already been submitted.")

    if student:
        existing = (
            db.query(Pass)
            .join(Payment)
            .filter(Pass.user_id == user.id, Payment.status == "approved")
            .all()
        )
        if any(
            "Fest Pass" in (old.pass_type, body.pass_type) or set(old.days) & set(days)
            for old in existing
        ):
            raise HTTPException(
                409, "You already have a registration covering this pass or day."
            )

    payment = Payment(
        user_id=user.id,
        reference=f"UPI_{body.upi_utr}"
        if upi
        else ("IITBBS_" if student else "RAZORPAY_") + checkout_id,
        checkout_id=checkout_id,
        amount=Decimal(amount),
        status="approved" if student else "pending",
        upi_utr=body.upi_utr,
        upi_proof=decode_proof(body.upi_proof) if upi else None,
    )
    db.add(payment)
    db.flush()
    if not student and not upi:
        order = razorpay.gateway_request(
            "POST",
            "orders",
            json={
                "amount": amount * 100,
                "currency": "INR",
                "receipt": checkout_id,
            },
        )
        if (
            order.get("amount") != amount * 100
            or order.get("currency") != "INR"
            or not order.get("id")
        ):
            raise HTTPException(502, "Razorpay returned an unexpected order.")
        payment.gateway_order_id = order["id"]
    db.add_all(
        [
            Pass(
                user_id=user.id,
                payment_id=payment.id,
                pass_type=body.pass_type,
                days=days,
                events=events,
                participant=person,
                qr=token_urlsafe(32) if student else None,
            )
            for person in participants
        ]
    )
    db.commit()
    return checkout_result(payment)


def checkout_result(payment):
    return {
        "status": payment.status,
        "payment_id": payment.id,
        "amount": int(payment.amount * 100),
        "currency": "INR",
        "order_id": payment.gateway_order_id,
        "key_id": razorpay.key_id() if payment.gateway_order_id else None,
    }
