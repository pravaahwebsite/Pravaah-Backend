from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.stay_payment import submit_stay_payment
from ..dtos.stay_payment import StayPayment

router = APIRouter()


@router.post("/accommodation/payment")
def stay_payment(body: StayPayment, user=Depends(current), db=Depends(database)):
    return submit_stay_payment(db, user, body)
