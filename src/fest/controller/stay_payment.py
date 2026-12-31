from fastapi import HTTPException

from src.users.models import User

from ..accommodation_capacity import check_availability, stay_days, stay_result
from ..models import Payment, Stay
from .upi_proof import decode_proof


def submit_stay_payment(db, user, body):
    db.query(User.id).filter(User.id == user.id).with_for_update().one()
    stay = (
        db.query(Stay)
        .filter_by(user_id=user.id, payment_id=body.payment_id)
        .one_or_none()
    )
    if stay is None:
        raise HTTPException(404, "Accommodation reservation not found.")
    payment = db.get(Payment, stay.payment_id, with_for_update=True)
    if (
        payment
        and payment.status in {"pending", "approved"}
        and payment.upi_utr == body.upi_utr
    ):
        return stay_result(stay, payment)
    if not payment or payment.status != "reserved":
        raise HTTPException(409, "This reservation already has a payment submission.")
    if db.query(Payment.id).filter(Payment.upi_utr == body.upi_utr).first():
        raise HTTPException(409, "This UTR has already been submitted.")
    check_availability(
        db, stay.category, stay.room_type, stay_days(stay), exclude_stay=stay.id
    )
    payment.upi_proof = decode_proof(body.upi_proof)
    payment.upi_utr = body.upi_utr
    payment.reference = f"UPI_{body.upi_utr}"
    payment.status = "pending"
    db.commit()
    return stay_result(stay, payment)
