from .. import models as m


def stats(db):
    return {
        "inside": db.query(m.Pass).filter_by(inside=True).count(),
        "approved": db.query(m.Payment).filter_by(status="approved").count(),
        "stay_requests": db.query(m.Stay).count(),
    }
