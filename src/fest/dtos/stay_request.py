from typing import Literal

from pydantic import EmailStr, Field, model_validator

from .body import Body
from .types import PassDay, Text


class StudentDetails(Body):
    name: Text
    email: EmailStr
    phone: str = Field(pattern=r"^[6-9][0-9]{9}$")
    college: Text


class StayRequest(Body):
    days: set[PassDay] = Field(min_length=1)
    category: Literal["boys", "girls"] | None = None
    room_type: Literal["single", "common"] | None = None
    student_details: StudentDetails | None = None

    @model_validator(mode="after")
    def validate_room_selection(self):
        if bool(self.category) != bool(self.room_type):
            raise ValueError("Choose both a hostel category and a room type.")
        if self.student_details and not self.category:
            raise ValueError("Choose a hostel before adding student details.")
        return self
