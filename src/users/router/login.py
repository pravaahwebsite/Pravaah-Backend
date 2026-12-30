from fastapi import APIRouter, Depends

from src.utils.db import database

from ..controller.login import login as logic
from ..dtos import Login

router = APIRouter()


@router.post("/auth/login")
def login(body: Login, db=Depends(database)):
    return logic(body, db)
