from typing import Literal
from uuid import UUID

from pydantic import Field

from ..pass_catalog import MAX_PARTICIPANTS
from .body import Body
from .participant import Participant
from .types import PassDay, Text


class Checkout(Body):
    checkout_id: UUID
    pass_type: Literal["Day Pass", "Visitor Pass", "Fest Pass", "Starnite Pass"]
    days: set[PassDay] = Field(min_length=1)
    events: dict[str, list[Text]] = Field(default_factory=dict)
    participants: list[Participant] = Field(min_length=1, max_length=MAX_PARTICIPANTS)
    upi_utr: str | None = Field(default=None, pattern=r"^[0-9]{12}$")
    upi_proof: str | None = Field(default=None, max_length=4194304)
