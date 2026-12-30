from fastapi import APIRouter, Depends, Header, Request
from starlette.concurrency import run_in_threadpool

from src.utils.db import database

from ..controller.payment_webhook import payment_webhook

router = APIRouter()


@router.post("/payments/webhook")
async def razorpay_webhook(
    request: Request,
    db=Depends(database),
    x_razorpay_signature: str = Header(default=""),
):
    return await run_in_threadpool(
        payment_webhook, await request.body(), x_razorpay_signature, db
    )
