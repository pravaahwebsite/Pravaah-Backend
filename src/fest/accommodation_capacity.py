from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import and_, or_

from .accommodation_catalog import STAY_WINDOWS
from .models import Payment, Settings, Stay

HOLD_TIME = timedelta(minutes=20)


def stay_days(stay):
    return [day for day in STAY_WINDOWS if getattr(stay, f"day{day}")]


def confirmed_stay():
    return or_(
        Payment.status == "approved",
        and_(Stay.payment_id.is_(None), Stay.room.is_not(None), Stay.room != ""),
    )


def stay_status(stay, payment):
    if not payment:
        return "legacy_assigned" if stay.room else "unpaid"
    if payment.status == "reserved":
        expires = (
            payment.timestamp.replace(tzinfo=payment.timestamp.tzinfo or timezone.utc)
            + HOLD_TIME
        )
        return "reserved" if expires > datetime.now(timezone.utc) else "expired"
    return payment.status


def room_capacities(db, *, lock=False):
    # Serialize availability checks and hold creation on the capacity settings.
    query = db.query(Settings.id, Settings.data).order_by(Settings.id)
    if lock:
        query = query.with_for_update()
    for row in query:
        if isinstance(row.data, dict) and isinstance(
            row.data.get("room_capacity"), dict
        ):
            return row.data["room_capacity"]
    return {}


def check_availability(db, category, room_type, days, *, exclude_stay=None):
    capacities = room_capacities(db, lock=True)
    key = f"{category}_{room_type}"
    active = (
        db.query(Stay.id)
        .outerjoin(Payment, Stay.payment_id == Payment.id)
        .filter(
            Stay.category == category,
            Stay.room_type == room_type,
            or_(
                confirmed_stay(),
                Payment.status == "pending",
                and_(
                    Payment.status == "reserved",
                    Payment.timestamp > datetime.now(timezone.utc) - HOLD_TIME,
                ),
            ),
        )
    )
    if exclude_stay:
        active = active.filter(Stay.id != exclude_stay)
    for day in days:
        day_capacity = capacities.get(str(day), {})
        capacity = day_capacity.get(key) if isinstance(day_capacity, dict) else None
        if type(capacity) is not int or capacity < 0:
            raise HTTPException(
                422,
                f"Accommodation capacity for this room type is not set for Day {day}.",
            )
        if active.filter(getattr(Stay, f"day{day}").is_(True)).count() >= capacity:
            raise HTTPException(422, f"This room type is full on Day {day}.")


def stay_result(stay, payment):
    return {
        "id": stay.id,
        "user_id": stay.user_id,
        "room": stay.room,
        "category": stay.category,
        "room_type": stay.room_type,
        "student_details": stay.student_details,
        "quoted_amount": stay.quoted_amount,
        "payment_id": stay.payment_id,
        "status": stay_status(stay, payment),
        **{f"day{day}": getattr(stay, f"day{day}") for day in STAY_WINDOWS},
        "hold_expires_at": (
            payment.timestamp.replace(tzinfo=payment.timestamp.tzinfo or timezone.utc)
            + HOLD_TIME
            if payment and payment.status == "reserved"
            else None
        ),
    }
