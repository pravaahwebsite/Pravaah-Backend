from typing import Literal

from .body import Body
from .types import PassDay, Text


class Scan(Body):
    qr: Text
    day: PassDay
    action: Literal["entry", "exit", "event"]
    event: Text | None = None
