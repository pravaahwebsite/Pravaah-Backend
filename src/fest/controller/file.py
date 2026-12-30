from fastapi import HTTPException, Response

from .. import models as m


def file(sid, db):
    s = db.get(m.Sponsor, sid)
    if not s or not s.attachment:
        raise HTTPException(404)
    file_type, extension = "application/octet-stream", "bin"
    for prefix, mime, suffix in (
        (b"%PDF-", "application/pdf", "pdf"),
        (b"\x89PNG\r\n\x1a\n", "image/png", "png"),
        (b"\xff\xd8\xff", "image/jpeg", "jpg"),
    ):
        if s.attachment.startswith(prefix):
            file_type, extension = mime, suffix
            break
    return Response(
        s.attachment,
        media_type=file_type,
        headers={
            "Content-Disposition": f'attachment; filename="sponsor-proposal.{extension}"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )
