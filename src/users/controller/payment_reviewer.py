from fastapi import Depends, HTTPException

from ..roles import STAFF_ROLES
from .current import current


def payment_reviewer(user=Depends(current)):
    if user.role not in STAFF_ROLES:
        raise HTTPException(403, "Payment review requires an admin role.")
    return user
