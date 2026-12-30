from secrets import token_urlsafe

from fastapi import HTTPException

from .. import razorpay
from ..models import Pass, Payment


def confirm_payment(body, user, db):
    order = (
        db.query(Payment)
        .filter_by(gateway_order_id=body.razorpay_order_id, user_id=user.id)
        .first()
    )
    if not order:
        raise HTTPException(404, "Order not found.")
    payload = f"{order.gateway_order_id}|{body.razorpay_payment_id}".encode()
    if not razorpay.valid_signature(
        payload, body.razorpay_signature, razorpay.key_secret()
    ):
        raise HTTPException(400, "Razorpay signature verification failed.")
    if (
        order.status == "approved"
        and order.gateway_payment_id == body.razorpay_payment_id
    ):
        return {"status": "approved"}

    entity = razorpay.gateway_request("GET", "payments/" + body.razorpay_payment_id)
    if (
        entity.get("id") != body.razorpay_payment_id
        or entity.get("order_id") != order.gateway_order_id
    ):
        raise HTTPException(400, "Payment does not match the order.")
    return finalize_payment(entity, db)


def finalize_payment(entity, db):
    order = (
        db.query(Payment)
        .filter_by(gateway_order_id=entity.get("order_id"))
        .populate_existing()
        .with_for_update()
        .first()
    )
    if not order or not order.gateway_order_id:
        raise HTTPException(404, "Order not found.")
    if entity.get("currency") != "INR" or entity.get("amount") != int(
        order.amount * 100
    ):
        raise HTTPException(400, "Payment amount or currency does not match the order.")
    if entity.get("status") != "captured":
        raise HTTPException(409, "Payment is awaiting capture.")
    payment_id = entity.get("id")
    if not isinstance(payment_id, str) or not payment_id.startswith("pay_"):
        raise HTTPException(400, "Invalid payment ID.")
    if order.status == "approved" and order.gateway_payment_id == payment_id:
        return {"status": "approved"}
    if order.status != "pending":
        raise HTTPException(409, "This order has already been processed.")
    order.gateway_payment_id = payment_id
    order.status = "approved"
    for ticket in db.query(Pass).filter_by(payment_id=order.id):
        ticket.qr = token_urlsafe(32)
    db.commit()
    return {"status": "approved"}
