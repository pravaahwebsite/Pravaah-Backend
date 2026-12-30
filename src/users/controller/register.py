from src.users.controller.passwords import passwords
from src.users.controller.session import session

from ..models import User


def register(body, db):
    user = User(
        username=body.username.lower(),
        name=body.name,
        email=body.email.lower(),
        password_hash=passwords.hash(body.password),
    )
    db.add(user)
    db.commit()
    return session(user)
