from fastapi import HTTPException
from sqlalchemy import or_

from ..models import User


def role_accounts(db, actor_id, email):
    rows = (
        db.query(User)
        .filter(or_(User.id == actor_id, User.email == email.lower()))
        .order_by(User.id)
        .populate_existing()
        .with_for_update()
        .all()
    )
    actor = next((account for account in rows if account.id == actor_id), None)
    if not actor:
        raise HTTPException(401)
    if actor.email == email.lower():
        raise HTTPException(422, "Choose another account.")
    return actor, next((account for account in rows if account.id != actor_id), None)
