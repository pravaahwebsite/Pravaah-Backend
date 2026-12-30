from fastapi import Depends, HTTPException

from .current import current
from ..roles import STAFF_ROLES


def scanner(user=Depends(current)):
    if user.role not in {*STAFF_ROLES, "scanner"}:
        raise HTTPException(403)
    return user
