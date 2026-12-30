import base64

from fastapi import HTTPException


def attachment(body):
    if not body.fileData:
        return None
    try:
        data = base64.b64decode(body.fileData.split(",")[-1], validate=True)
    except ValueError:
        raise HTTPException(422, "Invalid base64")
    if len(data) > 8388608:
        raise HTTPException(413)
    if not data.startswith((b"%PDF-", b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        raise HTTPException(415)
    return data
