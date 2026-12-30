from pydantic import EmailStr

from .body import Body
from .types import Text


class Participant(Body):
    name: Text
    email: EmailStr
    phone: Text
    college: Text
