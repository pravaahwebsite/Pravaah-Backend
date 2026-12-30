from .. import models as m


def events(user, db):
    return db.query(m.Event).filter_by(user_id=user.id).all()
