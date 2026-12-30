from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from .. import dtos as d
from ..controller.stay import stay as logic

router = APIRouter()


@router.post("/accommodation")
def stay(body: d.StayRequest, user=Depends(current), db=Depends(database)):
    return logic(body, user, db)
