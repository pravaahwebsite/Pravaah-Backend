from .. import models as m


def sponsors(db, limit=None, offset=0):
    s = m.Sponsor
    inquiries = (
        db.query(
            s.id,
            s.company,
            s.contact,
            s.email,
            s.phone,
            s.message,
            s.status,
            s.attachment.is_not(None).label("has_attachment"),
        )
        .order_by(s.company, s.id)
        .offset(offset)
        .limit(limit)
    )
    return [dict(row._mapping) for row in inquiries]
