from .. import models as m


def my_stay(user, db):
    return db.query(m.Stay).filter_by(user_id=user.id).first()
