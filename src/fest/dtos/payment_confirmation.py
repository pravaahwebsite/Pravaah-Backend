from pydantic import Field

from .body import Body


class PaymentConfirmation(Body):
    razorpay_order_id: str = Field(pattern=r"^order_[A-Za-z0-9]+$", max_length=64)
    razorpay_payment_id: str = Field(pattern=r"^pay_[A-Za-z0-9]+$", max_length=64)
    razorpay_signature: str = Field(pattern=r"^[0-9a-f]{64}$")
