from fastapi import HTTPException

from .. import razorpay
from ..models import Payment
from .confirm_payment import finalize_payment


def check_payment(order_id, user, db):
    order = (
        db.query(Payment).filter_by(user_id=user.id, gateway_order_id=order_id).first()
    )
    if not order:
        raise HTTPException(404, "Order not found.")
    if order.status != "pending":
        return {"status": order.status}

    payments = razorpay.gateway_request("GET", f"orders/{order_id}/payments")
    items = payments.get("items")
    if not isinstance(items, list):
        raise HTTPException(502, "Razorpay returned an unexpected payment response.")
    matching = [item for item in items if item.get("order_id") == order_id]
    for item in matching:
        if item.get("status") == "captured":
            return finalize_payment(item, db)
    if any(item.get("status") in {"authorized", "created"} for item in matching):
        return {"status": "awaiting_capture"}
    if any(item.get("status") == "failed" for item in matching):
        return {"status": "payment_failed"}
    return {"status": "unpaid"}
