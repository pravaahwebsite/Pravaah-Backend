from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.my_stay import my_stay as logic

router = APIRouter()


@router.get("/accommodation")
def my_stay(user=Depends(current), db=Depends(database)):
    return logic(user, db)
