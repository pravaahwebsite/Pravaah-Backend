from fastapi import APIRouter, Depends, HTTPException

from src.users.controller.payment_reviewer import payment_reviewer
from src.utils.db import database

from ..archive_payment_proofs import ArchiveUnavailable, copy_approved_receipt

router = APIRouter()


@router.post("/admin/payments/{payment_id}/archive")
def copy_payment_proof(
    payment_id: str, user=Depends(payment_reviewer), db=Depends(database)
):
    try:
        drive_id = copy_approved_receipt(db, payment_id)
    except ArchiveUnavailable as error:
        raise HTTPException(503, str(error)) from None
    if not drive_id:
        raise HTTPException(
            404, "No approved UPI screenshot was found for this payment."
        )
    return {"upi_drive_file_id": drive_id}
