from typing import Annotated

from fastapi import APIRouter, Depends, Path

from src.users.controller.current import current
from src.utils.db import database

from ..controller.check_payment import check_payment

router = APIRouter()
OrderId = Annotated[str, Path(pattern=r"^order_[A-Za-z0-9]+$", max_length=64)]


@router.post("/payments/orders/{order_id}/check")
def payment_status(order_id: OrderId, user=Depends(current), db=Depends(database)):
    return check_payment(order_id, user, db)
