from pydantic import EmailStr, Field

from .login import Login


class Signup(Login):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
