from fastapi import APIRouter, Depends

from src.users.controller.current import current

from ..controller.catalog import catalog

router = APIRouter()


@router.get("/passes/catalog")
def get_catalog(user=Depends(current)):
    return catalog(user)
