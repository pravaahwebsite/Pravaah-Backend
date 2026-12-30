from .. import razorpay
from ..pass_catalog import EVENTS, MAX_PARTICIPANTS, PASSES, free_eligible


def catalog(user):
    return {
        "passes": PASSES,
        "events": EVENTS,
        "student": free_eligible(user),
        "max_participants": 1 if free_eligible(user) else MAX_PARTICIPANTS,
        "razorpay_ready": razorpay.enabled(),
        "razorpay_test_mode": razorpay.key_id().startswith("rzp_test_"),
    }
