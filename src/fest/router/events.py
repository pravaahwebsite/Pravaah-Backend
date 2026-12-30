from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.events import events as logic

router = APIRouter()


@router.get("/events")
def events(user=Depends(current), db=Depends(database)):
    return logic(user, db)
