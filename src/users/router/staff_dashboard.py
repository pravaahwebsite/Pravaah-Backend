from typing import Annotated

from fastapi import APIRouter, Depends, Query

from src.utils.db import database

from ..controller.staff import staff
from ..controller.staff_dashboard import staff_dashboard

router = APIRouter()


@router.get("/admin/dashboard")
def dashboard(
    day: Annotated[int | None, Query(ge=0, le=3)] = None,
    stay_day: Annotated[int | None, Query(ge=1, le=3)] = None,
    user=Depends(staff),
    db=Depends(database),
):
    return staff_dashboard(db, user, day, stay_day)
