from typing import Annotated

from fastapi import APIRouter, Depends, Query

from src.utils.db import database

from ..controller.search_participants import search_participants
from ..controller.staff import staff

router = APIRouter()


@router.get("/admin/participants")
def participants(
    q: Annotated[str, Query(min_length=2, max_length=120)],
    user=Depends(staff),
    db=Depends(database),
):
    return search_participants(db, user, q)
