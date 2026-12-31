from fastapi import APIRouter

from ..accommodation_catalog import (
    ROOM_RATES,
    SINGLE_OCCUPANCY,
    STAY_TIME,
    STAY_WINDOWS,
)

router = APIRouter()


@router.get("/accommodation/catalog")
def stay_catalog():
    return {
        "rates": ROOM_RATES,
        "single_occupancy": SINGLE_OCCUPANCY,
        "days": [
            {"id": day, "from": start, "to": end, "time": STAY_TIME}
            for day, (start, end) in STAY_WINDOWS.items()
        ],
    }
