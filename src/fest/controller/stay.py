from fastapi import HTTPException

from src.users.models import User

from .. import models as m
from ..accommodation_capacity import check_availability, stay_result, stay_status
from ..accommodation_catalog import ROOM_RATES, STAY_WINDOWS


def stay(body, user, db):
    if user.email.lower().endswith("@iitbbs.ac.in"):
        raise HTTPException(
            403, "IIT Bhubaneswar students do not need accommodation registration."
        )
    fields = {f"day{day}": day in body.days for day in STAY_WINDOWS}
    fields.update(
        category=body.category,
        room_type=body.room_type,
        student_details=body.student_details.model_dump()
        if body.student_details
        else None,
        quoted_amount=ROOM_RATES[body.category][body.room_type][len(body.days)]
        if body.category
        else None,
    )
    db.query(User.id).filter(User.id == user.id).with_for_update().one()
    row = db.query(m.Stay).filter_by(user_id=user.id).one_or_none()
    prior = (
        db.get(m.Payment, row.payment_id, with_for_update=True)
        if row and row.payment_id
        else None
    )
    if row and stay_status(row, prior) in {
        "reserved",
        "pending",
        "approved",
        "legacy_assigned",
    }:
        if all(getattr(row, key) == value for key, value in fields.items()):
            return stay_result(row, prior)
        raise HTTPException(409, "You already have an active accommodation booking.")

    payment = None
    if body.category:
        check_availability(db, body.category, body.room_type, sorted(body.days))
        payment = m.Payment(
            user_id=user.id,
            reference="ACCOMMODATION_HOLD",
            status="reserved",
            amount=fields["quoted_amount"],
        )
        db.add(payment)
        db.flush()
    if row is None:
        row = m.Stay(user_id=user.id)
        db.add(row)
    for key, value in fields.items():
        setattr(row, key, value)
    row.payment_id = payment.id if payment else None
    db.commit()
    return stay_result(row, payment)
