from pydantic import Field, model_validator

from .body import Body
from .types import Day, Text


class Order(Body):
    pass_type: Text
    days: set[Day] = Field(min_length=1)
    reference: Text
    events: dict[str, list[Text]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_event_days(self):
        if self.events.keys() - {str(day) for day in self.days}:
            raise ValueError("Events must be on days covered by the pass")
        return self
