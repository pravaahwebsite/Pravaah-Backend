import os

from fastapi import HTTPException

from .. import models as m
from ..razorpay import enabled


def prototype_orders_enabled(db):
    return (
        os.getenv("ENABLE_LOCAL_PROTOTYPE_ORDERS") == "1"
        and db.get_bind().dialect.name == "sqlite"
        and not os.getenv("RENDER")
        and not enabled()
    )


def order(body, user, db):
    if not prototype_orders_enabled(db):
        raise HTTPException(410, "Use the pass checkout.")
    pay = m.Payment(user_id=user.id, reference=body.reference.upper())
    db.add(pay)
    db.flush()
    db.add(
        m.Pass(
            user_id=user.id,
            payment_id=pay.id,
            pass_type=body.pass_type,
            days=sorted(body.days),
            events={
                day: list(dict.fromkeys(name.casefold() for name in names))
                for day, names in body.events.items()
            },
        )
    )
    db.commit()
    return pay
