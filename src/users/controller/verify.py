import logging
import os

import firebase_admin
from fastapi import HTTPException
from firebase_admin import auth, credentials

logger = logging.getLogger("uvicorn.error")
FIREBASE_CLOCK_SKEW_SECONDS = 60

firebase_app = None
credential_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
if credential_path:
    try:
        credential = credentials.Certificate(credential_path)
        if credential.project_id:
            firebase_app = firebase_admin.initialize_app(credential)
            logger.info("Firebase Admin ready for project %s", firebase_app.project_id)
        else:
            logger.error("Firebase Admin credential is missing project_id")
    except FileNotFoundError:
        logger.error("Firebase Admin credentials file was not found")
    except OSError:
        logger.error("Firebase Admin credentials file could not be read")
    except (ValueError, AttributeError):
        logger.error("Firebase Admin credentials file is not a valid service account JSON")


def verify(token):
    if firebase_app is None:
        raise HTTPException(503, "Google sign-in is unavailable. Check Firebase configuration.")
    try:
        data = auth.verify_id_token(
            token,
            app=firebase_app,
            check_revoked=True,
            clock_skew_seconds=FIREBASE_CLOCK_SKEW_SECONDS,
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
