from pydantic import BaseModel, ConfigDict, Field


class Profile(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, str_max_length=200
    )
    name: str = Field(min_length=1)
    phone: str = ""
    college: str = ""
    gender: str = ""
