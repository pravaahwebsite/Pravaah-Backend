from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.confirm_payment import confirm_payment
from ..dtos.payment_confirmation import PaymentConfirmation

router = APIRouter()


@router.post("/payments/verify")
def verify_checkout(
    body: PaymentConfirmation, user=Depends(current), db=Depends(database)
):
    return confirm_payment(body, user, db)
