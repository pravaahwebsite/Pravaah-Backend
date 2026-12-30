from .. import models as m
from .attachment import attachment
from .notify import notify


def interest(body, tasks, db):
    row = m.Sponsor(
        company=body.company,
        contact=body.name,
        email=body.email,
        phone=body.phone,
        message=body.message,
        attachment=attachment(body),
    )
    db.add(row)
    db.commit()
    tasks.add_task(notify, row.company, row.id)
    return {"status": "success"}
