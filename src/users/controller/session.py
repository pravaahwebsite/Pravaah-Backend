import time
from hashlib import sha256
from uuid import uuid4

import jwt

from src.utils.settings import SECRET

from ..dtos import Public

SESSION_LIFETIME_SECONDS = 30 * 24 * 60 * 60


def token_digest(token):
    return sha256(token.encode()).hexdigest()


def session(user, firebase_token=None, firebase_expiry=None):
    claims = {
        "sub": user.id,
        "exp": int(time.time()) + SESSION_LIFETIME_SECONDS,
        "jti": uuid4().hex,
    }
    if firebase_token:
        claims["firebase_digest"] = token_digest(firebase_token)
        claims["firebase_exp"] = firebase_expiry
    token = jwt.encode(claims, SECRET, algorithm="HS256")
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": Public.model_validate(user, from_attributes=True),
    }
