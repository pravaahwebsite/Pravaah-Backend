import logging
import os

import firebase_admin
from fastapi import HTTPException
from firebase_admin import auth

logger = logging.getLogger("uvicorn.error")
FIREBASE_CLOCK_SKEW_SECONDS = 60

if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
    firebase_admin.initialize_app()


def verify(token):
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        raise HTTPException(503, "Firebase not configured")
    try:
        data = auth.verify_id_token(
            token, check_revoked=True, clock_skew_seconds=FIREBASE_CLOCK_SKEW_SECONDS
        )
    except auth.CertificateFetchError as error:
        logger.warning("Firebase login failed while fetching signing certificates")
        raise HTTPException(
            503, "Could not contact Firebase to verify sign-in"
        ) from error
    except (ValueError, firebase_admin.exceptions.FirebaseError) as error:
        reason = str(error).lower()
        if "token used too early" in reason:
            detail = "The backend clock is behind Firebase. Sync your system time and try again."
        elif (
            "audience" in reason
            or 'incorrect "aud"' in reason
            or 'incorrect "iss"' in reason
        ):
            detail = (
                "This Google sign-in token belongs to a different Firebase project."
            )
        elif isinstance(error, (auth.ExpiredIdTokenError, auth.RevokedIdTokenError)):
            detail = "Your Firebase session has expired or been revoked. Sign in again."
        else:
            detail = "Invalid Firebase token"
        logger.warning("Firebase login failed: %s (%s)", detail, type(error).__name__)
        raise HTTPException(401, detail) from error
    if (
        not data.get("email_verified")
        or data.get("firebase", {}).get("sign_in_provider") != "google.com"
    ):
        raise HTTPException(401)
    return data
