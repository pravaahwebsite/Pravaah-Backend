from collections import Counter

from sqlalchemy import func

from src.fest.accommodation_capacity import confirmed_stay
from src.fest.models import Log, Pass, Payment, Stay
from src.fest.pass_catalog import EVENTS, PASSES

from ..roles import STAFF_ROLES, assignable_roles, can_review_sponsors
from .accommodation_gauges import accommodation_gauges


def staff_dashboard(db, user, day=None, stay_day=None):
    info = {
        "role": user.role,
        "email": user.email,
        "is_primary": user.is_primary,
        "assignable_roles": assignable_roles(user),
        "can_review_payments": user.role in STAFF_ROLES,
        "can_review_sponsors": can_review_sponsors(user),
    }
    if user.role == "scanner":
        return info

    log_query = db.query(Log).order_by(Log.timestamp, Log.id)
    if day is not None:
        log_query = log_query.filter(Log.day == day)
    scan_count = 0
    entries = exits = 0
    inside = set()
    peak = 0
    recent = []
    for log in log_query.yield_per(500):
        scan_count += 1
        if log.type == "entry":
            entries += 1
            inside.add(log.pass_id)
            peak = max(peak, len(inside))
        elif log.type == "exit":
            exits += 1
            inside.discard(log.pass_id)
        recent.append(
            {
                "day": log.day,
                "type": log.type,
                "event": log.event,
                "time": log.timestamp,
            }
        )
        if len(recent) > 20:
            recent.pop(0)
    info.update(
        inside=db.query(Pass.id).filter_by(inside=True).count()
        if day is None
        else len(inside),
        peak_inside=peak,
        scan_count=scan_count,
        entries=entries,
        exits=exits,
        recent_scans=recent[::-1],
    )
    if user.role == "admin":
        return info

    confirmed = (
        db.query(Pass.pass_type, Pass.days, Pass.events)
        .join(Payment)
        .filter(Payment.status == "approved")
    )
    by_type = Counter({name: 0 for name in PASSES})
    by_event = Counter(
        {
            name.casefold(): 0
            for event_day, events in EVENTS.items()
            if day is None or day == event_day
            for name in events
        }
    )
    confirmed_passes = 0
    for ticket in confirmed.yield_per(500):
        if day is not None and day not in ticket.days:
            continue
        confirmed_passes += 1
        by_type[ticket.pass_type] += 1
        for event_day, events in (ticket.events or {}).items():
            if day is None or str(day) == event_day:
                by_event.update({name.casefold() for name in events})
    stay_query = db.query(Stay)
    if stay_day is not None:
        stay_query = stay_query.filter(getattr(Stay, f"day{stay_day}").is_(True))
    room_gauges, unclassified_stays = accommodation_gauges(db, stay_day)
    info.update(
        confirmed_passes=confirmed_passes,
        pass_types=dict(by_type),
        stay_requests=stay_query.count(),
        room_gauges=room_gauges,
        unclassified_stays=unclassified_stays,
        assigned_rooms=stay_query.outerjoin(Payment, Stay.payment_id == Payment.id)
        .filter(confirmed_stay())
        .count(),
        events={
            name: by_event[name.casefold()]
            for event_day, events in EVENTS.items()
            if day is None or day == event_day
            for name in events
        },
    )
    if user.role == "superaccount":
        info["confirmed_payments"] = (
            db.query(func.coalesce(func.sum(Payment.amount), 0))
            .filter(Payment.status == "approved")
            .scalar()
        )
    return info
