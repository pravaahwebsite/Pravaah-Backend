from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from .. import dtos as d
from ..controller.order import order as logic

router = APIRouter()


@router.post("/passes")
def order(body: d.Order, user=Depends(current), db=Depends(database)):
    return logic(body, user, db)
