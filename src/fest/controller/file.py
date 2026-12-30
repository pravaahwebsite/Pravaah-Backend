from fastapi import HTTPException, Response

from .. import models as m


def file(sid, db):
    s = db.get(m.Sponsor, sid)
    if not s or not s.attachment:
        raise HTTPException(404)
    return Response(
        s.attachment,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": "attachment",
            "X-Content-Type-Options": "nosniff",
        },
    )
