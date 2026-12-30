from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr


class RoleAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    role: Literal["user", "admin", "superadmin", "superaccount"]
