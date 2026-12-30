from fastapi import APIRouter, Depends

from src.utils.db import database

from ..controller.register import register as logic
from ..dtos import Signup

router = APIRouter()


@router.post("/auth/register", status_code=201)
def register(body: Signup, db=Depends(database)):
    return logic(body, db)
