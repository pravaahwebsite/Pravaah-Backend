from pydantic import BaseModel, Field

from .types import Username


class Login(BaseModel):
    username: Username
    password: str = Field(min_length=12, max_length=128)
