from fastapi import APIRouter, BackgroundTasks, Depends

from src.utils.db import database

from .. import dtos as d
from ..controller.interest import interest as logic

router = APIRouter()


@router.post("/sponsors")
def interest(body: d.Interest, tasks: BackgroundTasks, db=Depends(database)):
    return logic(body, tasks, db)
