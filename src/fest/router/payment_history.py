from fastapi import APIRouter, Depends, Query

from src.users.controller.payment_reviewer import payment_reviewer
from src.utils.db import database

from ..controller.payment_history import payment_history as logic

router = APIRouter()


@router.get("/admin/payments/history")
def payment_history(
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(payment_reviewer),
    db=Depends(database),
):
    return logic(db, limit, offset)
