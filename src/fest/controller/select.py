from .. import models as m


def select(body, user, db):
    name = body.name.casefold()
    row = db.query(m.Event).filter_by(user_id=user.id, name=name).first() or m.Event(
        user_id=user.id, name=name
    )
    row.is_selected = body.is_selected
    db.add(row)
    db.commit()
    return row
