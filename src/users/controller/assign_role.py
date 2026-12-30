import logging

from fastapi import HTTPException

from ..roles import RANKS, assignable_roles
from .role_accounts import role_accounts

logger = logging.getLogger("uvicorn.error")


def assign_role(db, actor_id, email, role):
    actor, target = role_accounts(db, actor_id, email)
    if role not in assignable_roles(actor):
        raise HTTPException(403, "Your role cannot make this assignment.")
    if not target:
        raise HTTPException(404, "That user must create an account first.")
    if actor.role == "superadmin" and target.role not in ("user", "admin"):
        raise HTTPException(403, "SuperAdmin can only change users and admins.")
    if target.is_primary or (
        not actor.is_primary and RANKS.get(target.role, 99) >= RANKS[actor.role]
    ):
        raise HTTPException(403, "You cannot change that user's role.")

    previous = target.role
    target.role = role
    db.commit()
    logger.info(
        "Staff role changed: actor=%s target=%s %s -> %s",
        actor.id,
        target.id,
        previous,
        role,
    )
    return {"email": target.email, "role": target.role}
