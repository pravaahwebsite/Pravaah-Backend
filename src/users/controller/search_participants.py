from fastapi import HTTPException
from sqlalchemy import or_

from src.fest.models import Pass, Payment

from ..models import User


def search_participants(db, user, query):
    if user.role == "scanner":
        raise HTTPException(403, "Participant search requires Admin access.")
    query = query.strip()
    if len(query) < 2:
        raise HTTPException(422, "Enter two or more characters.")
    fields = [Pass.participant[name].as_string() for name in ("name", "email", "phone")]
    fields.extend(
        [
            User.name,
            User.email,
            User.phone,
            Payment.reference,
            Payment.upi_utr,
            Payment.id,
        ]
    )
    matches = (
        db.query(Pass, User.name, Payment.status)
        .join(User, Pass.user_id == User.id)
        .join(Payment, Pass.payment_id == Payment.id)
        .filter(or_(*(field.icontains(query, autoescape=True) for field in fields)))
        .order_by(Payment.timestamp.desc(), Pass.id)
        .limit(30)
    )
    return [
        {
            "name": (ticket.participant or {}).get("name") or buyer,
            "pass_type": ticket.pass_type,
            "days": ticket.days,
            "status": status,
        }
        for ticket, buyer, status in matches
    ]
