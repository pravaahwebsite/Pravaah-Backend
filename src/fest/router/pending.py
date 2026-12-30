from fastapi import APIRouter, Depends

from src.users.controller.payment_reviewer import payment_reviewer
from src.utils.db import database

from ..controller.pending import pending as logic

router = APIRouter()


@router.get("/admin/payments")
def pending(user=Depends(payment_reviewer), db=Depends(database)):
    return logic(db)
