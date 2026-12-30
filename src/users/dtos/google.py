from pydantic import BaseModel

from .types import Username


class Google(BaseModel):
    id_token: str
    username: Username | None = None
