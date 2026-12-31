from pydantic import Field

from .body import Body


class StayPayment(Body):
    payment_id: str = Field(min_length=1, max_length=120)
    upi_utr: str = Field(pattern=r"^[0-9]{12}$")
    upi_proof: str = Field(min_length=1, max_length=4194304)
