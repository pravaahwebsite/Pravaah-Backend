from typing import Literal

from pydantic import Field, model_validator

from .body import Body
from .types import Day


class StayRequest(Body):
    days: set[Day] = Field(min_length=1)
    category: Literal["boys", "girls"] | None = None
    room_type: Literal["single", "common"] | None = None

    @model_validator(mode="after")
    def validate_room_selection(self):
        if bool(self.category) != bool(self.room_type):
            raise ValueError("Choose both a hostel category and a room type.")
        return self
