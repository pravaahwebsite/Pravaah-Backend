EVENTS = {
    0: [],
    1: [
        "Fashion Show",
        "Data Science Hackathon",
        "General Quiz",
        "Marcatus",
        "Startup Expo",
        "Face Painting",
        "Robo Soccer",
        "51-Hour Short Film",
        "Abhinay(StagePlay)",
    ],
    2: [
        "Comedy Night",
        "Web Hackathon",
        "Science & Technology Quiz",
        "B-Plan",
        "Enigma",
        "Innovation Expo",
        "Blast Off",
        "Robo Race",
        "Monoact",
        "Tamasha(Nukkad)",
    ],
    3: [
        "IPL Auction",
        "Solo Dance",
        "Group Dance",
        "Trekkon-Line Follower",
        "Street Battle",
    ],
}

PASSES = {
    "Day Pass": {"prices": {0: 75, 1: 149, 2: 149, 3: 199}, "select_events": True},
    "Visitor Pass": {"prices": {0: 75, 1: 99, 2: 99, 3: 149}, "select_events": False},
    "Fest Pass": {"price": 449, "days": [0, 1, 2, 3], "select_events": True},
    "Starnite Pass": {"price": 99, "days": [3], "select_events": False},
}

MAX_PARTICIPANTS = 10


def free_eligible(user):
    return bool(user.firebase_uid and user.email.lower().endswith("@iitbbs.ac.in"))
