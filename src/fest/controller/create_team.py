import secrets

from fastapi import HTTPException

from .. import models as m


def create_team(body, user, db):
    if (
        not db.query(m.Event)
        .filter_by(id=body.event_id, user_id=user.id, is_selected=True)
        .first()
    ):
        raise HTTPException(404)
    team = m.Team(
        **body.model_dump(), leader=user.id, team_code=secrets.token_urlsafe(12)
    )
    db.add(team)
    db.flush()
    db.add(m.Member(team_id=team.id, user_id=user.id))
    db.commit()
    return team
