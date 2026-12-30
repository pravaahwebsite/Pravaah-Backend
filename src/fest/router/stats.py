from fastapi import APIRouter, Depends

from src.users.controller.admin import admin
from src.utils.db import database

from ..controller.stats import stats as logic

router = APIRouter()


@router.get("/admin/stats")
def stats(user=Depends(admin), db=Depends(database)):
    return logic(db)
