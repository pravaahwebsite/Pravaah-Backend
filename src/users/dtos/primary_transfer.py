from pydantic import BaseModel, ConfigDict, EmailStr


class PrimaryTransfer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
