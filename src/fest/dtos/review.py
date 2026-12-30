from pydantic import Field

from .body import Body


class Review(Body):
    approved: bool
    amount: float = Field(ge=0, le=99999999, allow_inf_nan=False)
