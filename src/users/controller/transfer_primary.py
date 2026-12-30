import logging

from fastapi import HTTPException

from .role_accounts import role_accounts

logger = logging.getLogger("uvicorn.error")


def transfer_primary(db, actor_id, email):
    actor, target = role_accounts(db, actor_id, email)
    if actor.role != "superaccount" or not actor.is_primary:
        raise HTTPException(
            403, "Only the Primary SuperAccount can transfer ownership."
        )
    if not target or target.role != "superaccount":
        raise HTTPException(422, "The recipient must already be a SuperAccount.")

    actor.is_primary = False
    db.flush()
    target.is_primary = True
    db.commit()
    logger.info(
        "Primary SuperAccount transferred: actor=%s target=%s", actor.id, target.id
    )
    return {"email": target.email, "role": target.role, "is_primary": True}
