from fastapi import APIRouter, Depends

from src.users.controller.sponsor_reviewer import sponsor_reviewer
from src.utils.db import database

from ..controller.review_sponsor import review_sponsor as logic

router = APIRouter()


@router.put("/admin/sponsors/{sponsor_id}/review")
def review_sponsor(
    sponsor_id: str, user=Depends(sponsor_reviewer), db=Depends(database)
):
    return logic(db, sponsor_id)
