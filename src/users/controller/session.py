import time

import jwt

from src.utils.settings import SECRET

from ..dtos import Public


def session(user):
    token = jwt.encode(
        {"sub": user.id, "exp": int(time.time()) + 3600}, SECRET, algorithm="HS256"
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": Public.model_validate(user, from_attributes=True),
    }
