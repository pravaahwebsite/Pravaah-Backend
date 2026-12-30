from .. import models as m


def sponsors(db):
    s = m.Sponsor
    return [
        dict(row._mapping)
        for row in db.query(
            s.id, s.company, s.contact, s.email, s.phone, s.message, s.status
        )
    ]
