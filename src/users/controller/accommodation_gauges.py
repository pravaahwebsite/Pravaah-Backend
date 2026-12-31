from collections import Counter

from src.fest.models import Payment, Stay
from src.fest.accommodation_catalog import STAY_WINDOWS
from src.fest.accommodation_capacity import confirmed_stay, room_capacities

ROOM_CATEGORIES = ("boys_single", "boys_common", "girls_single", "girls_common")


def accommodation_gauges(db, stay_day):
    days = [stay_day] if stay_day is not None else list(STAY_WINDOWS)
    requested = {day: Counter() for day in days}
    assigned = {day: Counter() for day in days}
    unknown = 0
    bookings = db.query(Stay, confirmed_stay()).outerjoin(
        Payment, Stay.payment_id == Payment.id
    )
    for stay, confirmed in bookings.yield_per(500):
        covered = [day for day in days if getattr(stay, f"day{day}")]
        key = f"{stay.category}_{stay.room_type}"
        if key not in ROOM_CATEGORIES:
            unknown += bool(covered)
            continue
        for day in covered:
            requested[day][key] += 1
            if confirmed:
                assigned[day][key] += 1

    options = room_capacities(db)

    results = {}
    for key in ROOM_CATEGORIES:
        day = max(
            days,
            key=lambda value: (assigned[value][key], requested[value][key], -value),
        )
        configured = options.get(str(day), {})
        capacity = configured.get(key) if isinstance(configured, dict) else None
        results[key] = {
            "day": day,
            "requested": requested[day][key],
            "assigned": assigned[day][key],
            "capacity": capacity if type(capacity) is int and capacity >= 0 else None,
        }
    return results, unknown
