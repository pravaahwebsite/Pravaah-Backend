from fastapi import Depends, HTTPException

from .current import current


def admin(user=Depends(current)):
    if user.role != "admin":
        raise HTTPException(403)
    return user
