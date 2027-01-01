from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.utils.db import database

from ..controller.logout import logout as logic

router = APIRouter()


@router.post("/auth/logout")
def logout(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
    db: Annotated[Session, Depends(database)],
):
    return logic(credentials.credentials, db)
