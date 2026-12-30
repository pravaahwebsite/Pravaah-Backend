from pydantic import EmailStr, Field

from .body import Body
from .types import Text


class Interest(Body):
    name: Text
    company: Text
    email: EmailStr
    phone: Text
    message: str = Field(default="", max_length=3000)
    fileName: str | None = None
    fileType: str | None = None
    fileData: str | None = Field(default=None, max_length=11200000)
