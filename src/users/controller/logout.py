import time

from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

from ..models import RevokedToken
from .current import decode_session
from .session import token_digest


def logout(token, db):
    claims = decode_session(token)
    now = int(time.time())
    db.execute(delete(RevokedToken).where(RevokedToken.expires_at < now))
    revoked = {token_digest(token): claims["exp"]}
    firebase_digest = claims.get("firebase_digest")
    if firebase_digest and claims["firebase_exp"] >= now:
        revoked[firebase_digest] = claims["firebase_exp"]
    for digest, expires_at in revoked.items():
        if db.get(RevokedToken, digest) is None:
            try:
                with db.begin_nested():
                    db.add(RevokedToken(digest=digest, expires_at=expires_at))
                    db.flush()
            except IntegrityError:
                if db.get(RevokedToken, digest) is None:
                    raise
    db.commit()
    return {"status": "signed_out"}
