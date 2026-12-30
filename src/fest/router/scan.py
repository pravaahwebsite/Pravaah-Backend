from fastapi import APIRouter, Depends

from src.users.controller.scanner import scanner
from src.utils.db import database

from .. import dtos as d
from ..controller.scan import scan as logic

router = APIRouter()


@router.post("/scan")
def scan(body: d.Scan, user=Depends(scanner), db=Depends(database)):
    return logic(db, body, user)
