from fastapi import APIRouter, Depends

from src.users.controller.sponsor_reviewer import sponsor_reviewer
from src.utils.db import database

from ..controller.file import file as logic

router = APIRouter()


@router.get("/admin/sponsors/{sid}/file")
def file(sid: str, user=Depends(sponsor_reviewer), db=Depends(database)):
    return logic(sid, db)
