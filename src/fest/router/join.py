from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from .. import dtos as d
from ..controller.join import join as logic

router = APIRouter()


@router.post("/teams/join")
def join(code: d.Text, user=Depends(current), db=Depends(database)):
    return logic(code, user, db)
