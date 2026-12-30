from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.checkout import checkout
from ..dtos.checkout import Checkout

router = APIRouter()


@router.post("/passes/checkout", status_code=201)
def create_checkout(body: Checkout, user=Depends(current), db=Depends(database)):
    return checkout(body, user, db)
