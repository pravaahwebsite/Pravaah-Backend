from sqlalchemy import or_
from sqlalchemy.orm import defer

from .. import models as m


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
                "payment": {
                    "id": payment.id,
                    "user_id": payment.user_id,
                    "reference": payment.reference,
                    "upi_utr": payment.upi_utr,
                    "amount": payment.amount,
                    "status": payment.status,
                    "verified_credit": credit_amount,
                },
                "days": ticket.days,
                "pass_type": ticket.pass_type,
                "participant_count": 0,
            },
        )
        item["participant_count"] += 1
    return list(orders.values())
