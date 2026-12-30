from fastapi import HTTPException
from sqlalchemy.orm import defer

from ..models import Sponsor


def review_sponsor(db, sponsor_id):
    inquiry = (
        db.query(Sponsor)
        .options(defer(Sponsor.attachment))
        .filter(Sponsor.id == sponsor_id)
        .with_for_update()
        .one_or_none()
    )
    if inquiry is None:
        raise HTTPException(404, "Sponsor inquiry not found.")
    inquiry.status = "reviewed"
    db.commit()
    return {"id": inquiry.id, "status": inquiry.status}
