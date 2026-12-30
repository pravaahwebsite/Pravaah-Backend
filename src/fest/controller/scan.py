from fastapi import HTTPException

from ..models import Event, Log, Pass


def scan(db, body, user):
    ticket = db.query(Pass).filter_by(qr=body.qr).with_for_update().first()
    if not ticket or body.day not in ticket.days:
        raise HTTPException(403, "Invalid pass or day")
    event = None
    if body.action == "event":
        event = (body.event or "").casefold()
        if not ticket.inside:
            raise HTTPException(403, "Entry or event registration required")
        if ticket.events is None:
            # Passes purchased before checkout stored events on the profile.
            selected = (
                db.query(Event)
                .filter_by(user_id=ticket.user_id, name=event, is_selected=True)
                .first()
                is not None
            )
        else:
            selected = any(
                event == name.casefold()
                for name in ticket.events.get(str(body.day), [])
            )
        if not selected:
            raise HTTPException(403, "Event registration required")
        if db.query(Log).filter_by(pass_id=ticket.id, event=event).first():
            raise HTTPException(409, "Already attended")
    else:
        entering = body.action == "entry"
        if entering == ticket.inside:
            raise HTTPException(409, "Invalid gate transition")
        ticket.inside = entering
    db.add(
        Log(
            pass_id=ticket.id,
            user_id=ticket.user_id,
            scanned_by=user.id,
            type=body.action,
            day=body.day,
            event=event,
        )
    )
    db.commit()
    return {
        "inside": ticket.inside,
        "user_id": ticket.user_id,
        "participant_name": (ticket.participant or {}).get("name"),
    }
