from fastapi import HTTPException

from src.users.controller.session import session, token_digest
from src.users.controller.verify import FIREBASE_CLOCK_SKEW_SECONDS, verify

from ..models import RevokedToken, User


def google(body, db):
    if db.get(RevokedToken, token_digest(body.id_token)):
        raise HTTPException(401, "Google session signed out. Sign in again.")
    data = verify(body.id_token)
    user = db.query(User).filter_by(firebase_uid=data["uid"]).first()
    if not user:
        if not body.username:
            raise HTTPException(422, "Choose a username")
        user = User(
            username=body.username.lower(),
            email=data["email"].lower(),
            firebase_uid=data["uid"],
            name=data.get("name") or body.username,
        )
        db.add(user)
        db.commit()
    return session(user, body.id_token, data["exp"] + FIREBASE_CLOCK_SKEW_SECONDS)
