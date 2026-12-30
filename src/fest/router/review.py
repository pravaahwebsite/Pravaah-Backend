from fastapi import APIRouter, BackgroundTasks, Depends

from src.users.controller.payment_reviewer import payment_reviewer
from src.utils.db import database
from src.utils.settings import DRIVE_ROOT_FOLDER_ID

from .. import dtos as d
from ..archive_payment_proofs import archive_after_approval
from ..controller.review import review as logic

router = APIRouter()


@router.post("/admin/payments/{pid}")
def review(
    pid: str,
    body: d.Review,
    background: BackgroundTasks,
    user=Depends(payment_reviewer),
    db=Depends(database),
):
    result = logic(db, pid, body, user)
    if result.pop("archive_receipt") and DRIVE_ROOT_FOLDER_ID:
        background.add_task(archive_after_approval, pid)
    return result
