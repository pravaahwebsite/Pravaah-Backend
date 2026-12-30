from fastapi import HTTPException

from src.users.controller.passwords import passwords
from src.users.controller.session import session

from ..models import User


def login(body, db):
    user = db.query(User).filter_by(username=body.username.lower()).first()
    if (
        not user
        or not user.password_hash
        or (not passwords.verify(body.password, user.password_hash))
    ):
        raise HTTPException(401, "Invalid credentials")
    return session(user)
