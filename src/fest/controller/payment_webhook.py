import json
import os

from fastapi import HTTPException

from .. import razorpay
from .confirm_payment import finalize_payment


def payment_webhook(raw, signature, db):
    secret = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")
    if not razorpay.valid_signature(raw, signature, secret):
        raise HTTPException(400, "Invalid webhook signature.")
    try:
        event = json.loads(raw)
        if event["event"] != "payment.captured":
            return {"status": "ignored"}
        payment = event["payload"]["payment"]["entity"]
    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(400, "Invalid webhook payload.") from error
    try:
        return finalize_payment(payment, db)
    except HTTPException as error:
        if error.status_code == 404:
            return {"status": "ignored"}
        raise
