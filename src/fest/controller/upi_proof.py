import base64
import binascii

from fastapi import HTTPException


def decode_proof(encoded):
    try:
        image = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as error:
        raise HTTPException(
            422, "Upload a valid PNG or JPEG payment screenshot."
        ) from error
    if not image.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        raise HTTPException(422, "The payment screenshot must be a PNG or JPEG.")
    return image
