from sqlalchemy.orm import defer

from .. import models as m
from ..accommodation_capacity import stay_result


def my_stay(user, db):
    row = (
        db.query(m.Stay, m.Payment)
        .options(defer(m.Payment.upi_proof))
        .outerjoin(m.Payment, m.Stay.payment_id == m.Payment.id)
        .filter(m.Stay.user_id == user.id)
        .first()
    )
    return stay_result(*row) if row else None
