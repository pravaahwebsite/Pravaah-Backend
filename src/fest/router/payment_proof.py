from fastapi import APIRouter, Depends, HTTPException, Response

from src.users.controller.payment_reviewer import payment_reviewer
from src.utils.db import database

from ..models import Payment

router = APIRouter()


@router.get("/admin/payments/{payment_id}/proof")
def payment_proof(
    payment_id: str, user=Depends(payment_reviewer), db=Depends(database)
):
    payment = db.get(Payment, payment_id)
    if not payment or not payment.upi_proof:
        raise HTTPException(404, "Payment screenshot not found.")
    is_png = payment.upi_proof.startswith(b"\x89PNG")
    extension = "png" if is_png else "jpg"
    return Response(
        payment.upi_proof,
        media_type="image/png" if is_png else "image/jpeg",
        headers={
            "Content-Disposition": f'attachment; filename="upi-receipt.{extension}"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )
