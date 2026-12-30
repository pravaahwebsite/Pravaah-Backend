from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from .. import dtos as d
from ..controller.create_team import create_team as logic

router = APIRouter()


@router.post("/teams")
def create_team(body: d.Group, user=Depends(current), db=Depends(database)):
    return logic(body, user, db)
