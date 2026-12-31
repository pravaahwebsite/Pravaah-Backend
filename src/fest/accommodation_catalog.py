"""Accommodation rates from the previous PRAVAAH checkout."""

STAY_WINDOWS = {
    0: ("Feb 5", "Feb 6"),
    1: ("Feb 6", "Feb 7"),
    2: ("Feb 7", "Feb 8"),
    3: ("Feb 8", "Feb 9"),
}
STAY_TIME = "9:00 AM"
ROOM_RATES = {
    "boys": {
        "single": (0, 1, 2, 3, 4),
        #(0, 999, 1799, 2499, 3199)
        #0,1,2,3,4 nights cost
        "common": (0, 649, 1299, 1699, 2199),
    },
    "girls": {
        "single": (0, 799, 1399, 1999, 2599),
        "common": (0, 649, 1299, 1699, 2199),
    },
}
SINGLE_OCCUPANCY = {"boys": "Double occupancy", "girls": "Triple occupancy"}
