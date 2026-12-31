from src.fest.accommodation_catalog import STAY_WINDOWS
from src.fest.accommodation_capacity import stay_status
from src.fest.models import Payment, Stay

from ..models import User


def staff_accommodation_records(db, day, offset):
    query = (
        db.query(Stay, User.name, User.email, User.phone, User.college, Payment)
        .options(defer(Payment.upi_proof))
        .join(User, User.id == Stay.user_id)
        .outerjoin(Payment, Stay.payment_id == Payment.id)
    )
    if day is not None:
        query = query.filter(getattr(Stay, f"day{day}").is_(True))
    query = query.order_by(User.name, Stay.id).offset(offset).limit(31)

    items = []
    for stay, name, email, phone, college, payment in query:
        student = stay.student_details or {}
        items.append(
            {
                "id": stay.id,
                "name": student.get("name") or name,
                "email": student.get("email") or email,
                "phone": student.get("phone") or phone,
                "college": student.get("college") or college,
                "days": [day for day in STAY_WINDOWS if getattr(stay, f"day{day}")],
                "category": stay.category,
                "room_type": stay.room_type,
                "room": (stay.room or "").strip() or None,
                "status": stay_status(stay, payment),
                "quoted_amount": stay.quoted_amount,
            }
        )
    return items


from sqlalchemy.orm import defer
