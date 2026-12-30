from fastapi import APIRouter, Depends

from src.users.controller.admin import admin
from src.utils.db import database

from ..controller.sponsors import sponsors as logic

router = APIRouter()


@router.get("/admin/sponsors")
def sponsors(user=Depends(admin), db=Depends(database)):
    return logic(db)
