from fastapi import APIRouter, Depends, Query, Response

from src.users.controller.sponsor_reviewer import sponsor_reviewer
from src.utils.db import database

from ..controller.sponsors import sponsors as logic

router = APIRouter()


@router.get("/admin/sponsors")
def sponsors(
    response: Response,
    limit: int | None = Query(None, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(sponsor_reviewer),
    db=Depends(database),
):
    response.headers["Cache-Control"] = "no-store"
    return logic(db, limit, offset)
