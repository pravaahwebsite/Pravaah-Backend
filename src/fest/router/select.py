from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from .. import dtos as d
from ..controller.select import select as logic

router = APIRouter()


@router.put("/events")
def select(body: d.Selection, user=Depends(current), db=Depends(database)):
    return logic(body, user, db)
