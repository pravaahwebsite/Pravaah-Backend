from pydantic import BaseModel, ConfigDict


class Body(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
