from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from src.fest.models import Log, Pass, Payment
from src.utils.db import database

from ..controller.staff import staff
from ..models import User

router = APIRouter()


@router.get("/admin/records/{kind}")
def records(
    kind: Literal["passes", "scans"],
    offset: Annotated[int, Query(ge=0, le=100000)] = 0,
    day: Annotated[int | None, Query(ge=0, le=3)] = None,
    user=Depends(staff),
    db=Depends(database),
):
    if user.role == "scanner" or (kind == "passes" and user.role == "admin"):
        raise HTTPException(403, "This role cannot view these records.")
    if kind == "scans":
        query = db.query(Log).order_by(Log.timestamp.desc(), Log.id)
        if day is not None:
            query = query.filter(Log.day == day)
        items = [
            {
                "day": row.day,
                "type": row.type,
                "event": row.event,
                "time": row.timestamp,
            }
            for row in query.offset(offset).limit(31)
        ]
    else:
        query = (
            db.query(Pass, User.name, Payment.status)
            .join(User, Pass.user_id == User.id)
            .join(Payment, Pass.payment_id == Payment.id)
            .order_by(Payment.timestamp.desc(), Pass.id)
        )
        items = [
            {
                "name": (ticket.participant or {}).get("name") or buyer,
                "pass_type": ticket.pass_type,
                "days": ticket.days,
                "status": status,
            }
            for ticket, buyer, status in query.offset(offset).limit(31)
        ]
    return {
        "items": items[:30],
        "next_offset": offset + 30 if len(items) > 30 else None,
    }
