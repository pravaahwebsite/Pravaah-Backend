from fastapi import Depends, HTTPException

from ..roles import can_review_sponsors
from .current import current


def sponsor_reviewer(user=Depends(current)):
    if not can_review_sponsors(user):
        raise HTTPException(403, "Sponsor inquiries require a SuperAccount.")
    return user
