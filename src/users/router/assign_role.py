from fastapi import APIRouter, Depends

from src.utils.db import database

from ..controller.assign_role import assign_role
from ..controller.staff import staff
from ..dtos.role_assignment import RoleAssignment

router = APIRouter()


@router.put("/admin/roles")
def update_role(body: RoleAssignment, user=Depends(staff), db=Depends(database)):
    return assign_role(db, user.id, body.email, body.role)
