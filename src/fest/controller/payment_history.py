from sqlalchemy import func

from ..models import Pass, Payment, Stay


def payment_history(db, limit, offset):
    rows = (
        db.query(
            Payment.id,
            Payment.upi_utr,
            Payment.amount,
            Payment.timestamp,
            Payment.upi_drive_file_id,
            Payment.upi_proof.is_not(None).label("has_screenshot"),
        )
        .filter(Payment.status == "approved", Payment.upi_utr.is_not(None))
        .order_by(Payment.timestamp.desc(), Payment.id.desc())
        .offset(offset)
        .limit(limit + 1)
        .all()
    )
    payments = rows[:limit]
    if not payments:
        return {"items": [], "has_more": False}
    passes = {
        payment_id: (pass_type, count)
        for payment_id, pass_type, count in (
            db.query(Pass.payment_id, func.min(Pass.pass_type), func.count(Pass.id))
            .filter(Pass.payment_id.in_([payment.id for payment in payments]))
            .group_by(Pass.payment_id)
        )
    }
    for (payment_id,) in db.query(Stay.payment_id).filter(
        Stay.payment_id.in_([payment.id for payment in payments])
    ):
        passes[payment_id] = ("Accommodation", 1)
    return {
        "items": [
            {
                **payment._mapping,
                "pass_type": passes.get(payment.id, (None, 0))[0],
                "participant_count": passes.get(payment.id, (None, 0))[1],
            }
            for payment in payments
        ],
        "has_more": len(rows) > limit,
    }
