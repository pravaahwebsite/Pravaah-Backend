import secrets
from decimal import Decimal

from fastapi import HTTPException

from ..accommodation_capacity import check_availability, stay_days
from ..models import Pass, Payment, Stay, UpiCredit
from .order import prototype_orders_enabled


def review(db, pid, body, user):
    payment = db.query(Payment).filter_by(id=pid).with_for_update().first()
    if not payment:
        raise HTTPException(404)
    if payment.checkout_id and not payment.upi_utr:
        raise HTTPException(409, "Checkout payments are confirmed by Razorpay.")
    if payment.status != "pending":
        raise HTTPException(409, "Already reviewed")
    stay = db.query(Stay).filter_by(payment_id=pid).one_or_none()
    if stay and body.approved and not payment.upi_utr:
        raise HTTPException(422, "Accommodation requires a verified UPI payment.")
    if payment.upi_utr:
        if body.approved:
            credit = db.get(UpiCredit, payment.upi_utr, with_for_update=True)
            if credit is None:
                raise HTTPException(
                    422, "No verified recipient credit matches this UTR."
                )
            if (
                credit.amount != payment.amount
                or Decimal(str(body.amount)) != payment.amount
            ):
                raise HTTPException(
                    422, "The verified credit must match the order total."
                )
    else:
        if body.approved and not prototype_orders_enabled(db):
            raise HTTPException(
                422, "This order has no verifiable payment. Use pass checkout."
            )
        payment.amount = body.amount
    payment.reviewed_by = user.id
    payment.status = "approved" if body.approved else "rejected"
    if body.approved:
        if stay:
            check_availability(
                db, stay.category, stay.room_type, stay_days(stay), exclude_stay=stay.id
            )
        else:
            for ticket in db.query(Pass).filter_by(payment_id=pid):
                ticket.qr = secrets.token_urlsafe(32)
    db.commit()
    return {
        "status": payment.status,
        "archive_receipt": body.approved and bool(payment.upi_utr),
    }
