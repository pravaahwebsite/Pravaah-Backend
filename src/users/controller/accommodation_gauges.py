from collections import Counter

from src.fest.models import Settings, Stay

ROOM_CATEGORIES = ("boys_single", "boys_common", "girls_single", "girls_common")


def accommodation_gauges(db, stay_day):
    days = [stay_day] if stay_day is not None else [1, 2, 3]
    requested = {day: Counter() for day in days}
    assigned = {day: Counter() for day in days}
    unknown = 0
    for stay in db.query(Stay).yield_per(500):
        covered = [day for day in days if getattr(stay, f"day{day}")]
        key = f"{stay.category}_{stay.room_type}"
        if key not in ROOM_CATEGORIES:
            unknown += bool(covered)
            continue
        for day in covered:
            requested[day][key] += 1
            if stay.room and stay.room.strip():
                assigned[day][key] += 1

    options = {}
    for (data,) in db.query(Settings.data).order_by(Settings.id):
        if isinstance(data, dict) and isinstance(data.get("room_capacity"), dict):
            options = data["room_capacity"]
            break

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
