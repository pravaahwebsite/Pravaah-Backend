from fastapi import HTTPException

from src.users.controller.session import session
from src.users.controller.verify import verify

from ..models import User


def google(body, db):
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
    return session(user)
