from fastapi import Depends, HTTPException

from ..roles import STAFF_ROLES
from .current import current


def staff(user=Depends(current)):
    if user.role not in (*STAFF_ROLES, "scanner"):
        raise HTTPException(403, "Staff access required.")
    return user
