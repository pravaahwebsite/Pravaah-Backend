from fastapi import HTTPException

from .. import models as m


def join(code, user, db):
    team = db.query(m.Team).filter_by(team_code=code).first()
    if not team:
        raise HTTPException(404)
    name = db.get(m.Event, team.event_id).name
    if (
        not db.query(m.Event)
        .filter_by(user_id=user.id, name=name, is_selected=True)
        .first()
    ):
        raise HTTPException(409, "Select the event first")
    db.add(m.Member(team_id=team.id, user_id=user.id))
    db.commit()
    return {"team_id": team.id}
