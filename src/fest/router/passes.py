from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.passes import passes as logic

router = APIRouter()


@router.get("/passes")
def passes(user=Depends(current), db=Depends(database)):
    return logic(user, db)
