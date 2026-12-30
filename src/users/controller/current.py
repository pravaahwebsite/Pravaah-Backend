import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from src.utils.db import database
from src.utils.settings import SECRET

from ..models import User


def current(credentials=Depends(HTTPBearer()), db=Depends(database)):
    try:
        uid = jwt.decode(
            credentials.credentials,
            SECRET,
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, uid)
    if not user:
        raise HTTPException(401)
    return user
