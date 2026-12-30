from fastapi import APIRouter, Depends

from src.users.controller.current import current
from src.utils.db import database

from ..controller.profile import profile as logic
from ..dtos import Profile, Public

router = APIRouter()


@router.put("/me", response_model=Public)
def profile(body: Profile, user=Depends(current), db=Depends(database)):
    return logic(body, user, db)
