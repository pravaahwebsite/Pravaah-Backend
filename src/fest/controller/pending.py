from sqlalchemy import or_
from sqlalchemy.orm import defer

from .. import models as m
from ..accommodation_capacity import stay_days


def payment_summary(payment, credit_amount):
    return {
        "id": payment.id,
        "user_id": payment.user_id,
        "reference": payment.reference,
        "upi_utr": payment.upi_utr,
        "amount": payment.amount,
        "status": payment.status,
        "verified_credit": credit_amount,
    }


def pending(db):
    orders = {}
    for payment, ticket, credit_amount in (
        db.query(m.Payment, m.Pass, m.UpiCredit.amount)
        .options(defer(m.Payment.upi_proof))
        .join(m.Pass)
        .outerjoin(m.UpiCredit, m.Payment.upi_utr == m.UpiCredit.utr)
        .filter(
            m.Payment.status == "pending",
            or_(m.Payment.checkout_id.is_(None), m.Payment.upi_utr.is_not(None)),
        )
    ):
        item = orders.setdefault(
            payment.id,
            {
                "payment": payment_summary(payment, credit_amount),
                "days": ticket.days,
                "pass_type": ticket.pass_type,
                "participant_count": 0,
            },
        )
        item["participant_count"] += 1
    for payment, stay, credit_amount in (
        db.query(m.Payment, m.Stay, m.UpiCredit.amount)
        .options(defer(m.Payment.upi_proof))
        .join(m.Stay, m.Stay.payment_id == m.Payment.id)
        .outerjoin(m.UpiCredit, m.Payment.upi_utr == m.UpiCredit.utr)
        .filter(m.Payment.status == "pending", m.Payment.upi_utr.is_not(None))
    ):
        orders[payment.id] = {
            "payment": payment_summary(payment, credit_amount),
            "days": stay_days(stay),
            "pass_type": "Accommodation",
            "participant_count": 1,
            "room_type": stay.room_type,
            "category": stay.category,
        }
    return list(orders.values())
