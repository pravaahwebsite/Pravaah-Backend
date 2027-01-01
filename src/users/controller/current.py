import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from src.utils.db import database
from src.utils.settings import SECRET

from ..models import RevokedToken, User
from .session import token_digest


def decode_session(token):
    try:
        return jwt.decode(
            token,
            SECRET,
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")


def current(credentials=Depends(HTTPBearer()), db=Depends(database)):
    token = credentials.credentials
    claims = decode_session(token)
    if db.get(RevokedToken, token_digest(token)):
        raise HTTPException(401, "Session signed out")
    user = db.get(User, claims["sub"])
    if not user:
        raise HTTPException(401)
    return user
