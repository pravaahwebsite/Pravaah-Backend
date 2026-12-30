from fastapi import APIRouter, Depends

from src.users.controller.admin import admin
from src.utils.db import database

from ..controller.file import file as logic

router = APIRouter()


@router.get("/admin/sponsors/{sid}/file")
def file(sid: str, user=Depends(admin), db=Depends(database)):
    return logic(sid, db)
