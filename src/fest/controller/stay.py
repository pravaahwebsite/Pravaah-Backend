from .. import models as m


def stay(body, user, db):
    row = m.Stay(
        user_id=user.id,
        day1=1 in body.days,
        day2=2 in body.days,
        day3=3 in body.days,
        category=body.category,
        room_type=body.room_type,
    )
    db.add(row)
    db.commit()
    return row
