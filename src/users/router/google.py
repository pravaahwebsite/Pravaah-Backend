from fastapi import APIRouter, Depends

from src.utils.db import database

from ..controller.google import google as logic
from ..dtos import Google

router = APIRouter()


@router.post("/auth/google")
def google(body: Google, db=Depends(database)):
    return logic(body, db)
