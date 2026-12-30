from fastapi import APIRouter, Depends

from src.users.controller.current import current

from ..controller.me import me as logic
from ..dtos import Public

router = APIRouter()


@router.get("/me", response_model=Public)
def me(user=Depends(current)):
    return logic(user)
