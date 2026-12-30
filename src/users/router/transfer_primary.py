from fastapi import APIRouter, Depends

from src.utils.db import database

from ..controller.staff import staff
from ..controller.transfer_primary import transfer_primary
from ..dtos.primary_transfer import PrimaryTransfer

router = APIRouter()


@router.post("/admin/roles/transfer-primary")
def transfer(body: PrimaryTransfer, user=Depends(staff), db=Depends(database)):
    return transfer_primary(db, user.id, body.email)
