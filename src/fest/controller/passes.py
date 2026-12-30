from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import defer

from .. import models as m


def passes(user, db):
    return [
        dict(
            ticket=jsonable_encoder(t, exclude={"events", "participant"}),
            status=p.status,
            payment_method="upi" if p.upi_utr else None,
            amount=p.amount,
            participant_name=(t.participant or {}).get("name"),
            events=(t.events or {}) if p.status == "approved" else {},
        )
        for t, p in db.query(m.Pass, m.Payment)
        .options(defer(m.Payment.upi_proof))
        .join(m.Payment)
        .filter(m.Pass.user_id == user.id)
    ]
