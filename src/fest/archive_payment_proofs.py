"""Copy approved UPI receipts to the private PRAVAAH Payments folder."""

import json
import logging
import os
from argparse import ArgumentParser
from contextlib import contextmanager
from uuid import uuid4

import google.auth
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import AuthorizedSession
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from requests import HTTPError, RequestException

from src.utils.db import Session
from src.utils.settings import DRIVE_ROOT_FOLDER_ID

from .models import Payment

FILES_URL = "https://www.googleapis.com/drive/v3/files"
FOLDER_TYPE = "application/vnd.google-apps.folder"
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive"
logger = logging.getLogger(__name__)


class ArchiveUnavailable(Exception):
    pass


def require_private_folder(drive, folder_id):
    params = {"supportsAllDrives": "true", "fields": "nextPageToken,permissions(type)"}
    while True:
        response = drive.get(
            f"{FILES_URL}/{folder_id}/permissions", params=params, timeout=20
        )
        response.raise_for_status()
        page = response.json()
        if any(
            permission["type"] in {"anyone", "domain"}
            for permission in page["permissions"]
        ):
            raise ArchiveUnavailable(
                "Use a private Drive folder shared only with the intended team."
            )
        if not page.get("nextPageToken"):
            return
        params["pageToken"] = page["nextPageToken"]


def find_file(drive, parent_id, condition):
    response = drive.get(
        FILES_URL,
        params={
            "q": f"'{parent_id}' in parents and trashed = false and {condition}",
            "includeItemsFromAllDrives": "true",
            "supportsAllDrives": "true",
            "fields": "nextPageToken,files(id)",
            "pageSize": 2,
        },
        timeout=20,
    )
    response.raise_for_status()
    result = response.json()
    files = result["files"]
    if len(files) > 1 or result.get("nextPageToken"):
        raise ArchiveUnavailable(
            "Drive has duplicate archive items. Resolve the duplicates before retrying."
        )
    return files[0]["id"] if files else None


def payments_folder(drive, root_id):
    require_private_folder(drive, root_id)
    folder_id = find_file(
        drive, root_id, f"name = 'Payments' and mimeType = '{FOLDER_TYPE}'"
    )
    if folder_id is None:
        response = drive.post(
            FILES_URL,
            params={"supportsAllDrives": "true", "fields": "id"},
            json={"name": "Payments", "mimeType": FOLDER_TYPE, "parents": [root_id]},
            timeout=20,
        )
        response.raise_for_status()
        folder_id = response.json()["id"]
    require_private_folder(drive, folder_id)
    return folder_id


def archive_receipt(drive, folder_id, payment):
    existing = find_file(
        drive,
        folder_id,
        f"appProperties has {{ key='pravaahPaymentId' and value='{payment.id}' }}",
    )
    if existing:
        return existing
    is_png = payment.upi_proof.startswith(b"\x89PNG")
    extension = "png" if is_png else "jpg"
    file_type = "image/png" if is_png else "image/jpeg"
    metadata = {
        "name": f"upi-{payment.id}.{extension}",
        "parents": [folder_id],
        "appProperties": {"pravaahPaymentId": payment.id},
    }
    boundary = uuid4().hex
    separator = f"--{boundary}\r\n".encode()
    body = b"".join(
        (
            separator,
            b"Content-Type: application/json; charset=UTF-8\r\n\r\n",
            json.dumps(metadata).encode(),
            b"\r\n",
            separator,
            f"Content-Type: {file_type}\r\n\r\n".encode(),
            payment.upi_proof,
            f"\r\n--{boundary}--\r\n".encode(),
        )
    )
    response = drive.post(
        "https://www.googleapis.com/upload/drive/v3/files",
        params={"uploadType": "multipart", "supportsAllDrives": "true", "fields": "id"},
        headers={"Content-Type": f"multipart/related; boundary={boundary}"},
        data=body,
        timeout=45,
    )
    response.raise_for_status()
    return response.json()["id"]


@contextmanager
def drive_session():
    path = os.getenv("GOOGLE_DRIVE_ARCHIVE_CREDENTIALS")
    try:
        if path:
            credentials, _ = google.auth.load_credentials_from_file(
                path, scopes=[DRIVE_SCOPE]
            )
        else:
            credentials, _ = google.auth.default(scopes=[DRIVE_SCOPE])
        with AuthorizedSession(credentials) as drive:
            yield drive, credentials
    except HTTPError as error:
        response = error.response
        try:
            reasons = response.json().get("error", {}).get("errors", [])
        except ValueError:
            reasons = []
        reason = reasons[0].get("reason") if reasons else "unknown"
        raise ArchiveUnavailable(
            f"Google Drive rejected the archive request ({response.status_code}, {reason})."
        ) from None
    except GoogleAuthError:
        raise ArchiveUnavailable(
            "Drive authorization failed. Check the archive credentials on the backend."
        ) from None
    except RequestException:
        raise ArchiveUnavailable(
            "Could not reach Google Drive. Try copying again."
        ) from None


def archive_destination(drive, credentials):
    if not DRIVE_ROOT_FOLDER_ID:
        raise ArchiveUnavailable(
            "Set GOOGLE_DRIVE_ROOT_FOLDER_ID to the private PRAVAAH folder."
        )
    response = drive.get(
        f"{FILES_URL}/{DRIVE_ROOT_FOLDER_ID}",
        params={
            "fields": "driveId,capabilities(canAddChildren)",
            "supportsAllDrives": "true",
        },
        timeout=20,
    )
    response.raise_for_status()
    folder = response.json()
    if isinstance(credentials, ServiceAccountCredentials) and not folder.get("driveId"):
        raise ArchiveUnavailable(
            "This folder is in My Drive. Set up Drive OAuth for its owner, or use a Workspace Shared drive."
        )
    if not folder.get("capabilities", {}).get("canAddChildren"):
        raise ArchiveUnavailable(
            "The Drive archive account needs permission to upload to the PRAVAAH folder."
        )
    return payments_folder(drive, DRIVE_ROOT_FOLDER_ID)


def copy_approved_receipt(db, payment_id):
    payment = (
        db.query(Payment)
        .filter(
            Payment.id == payment_id,
            Payment.status == "approved",
            Payment.upi_utr.is_not(None),
            Payment.upi_proof.is_not(None),
        )
        .with_for_update()
        .first()
    )
    if payment is None:
        return None
    if payment.upi_drive_file_id:
        return payment.upi_drive_file_id
    with drive_session() as (drive, credentials):
        folder = archive_destination(drive, credentials)
        payment.upi_drive_file_id = archive_receipt(drive, folder, payment)
    db.commit()
    return payment.upi_drive_file_id


def archive_after_approval(payment_id):
    try:
        with Session() as db:
            copy_approved_receipt(db, payment_id)
    except ArchiveUnavailable as error:
        logger.warning("Approved receipt is still available in Supabase. %s", error)
    except Exception:
        logger.error(
            "Could not archive an approved receipt. Retry from Payment history."
        )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--folder-only",
        action="store_true",
        help="Create or check the folder without uploading receipts.",
    )
    args = parser.parse_args()
    try:
        with drive_session() as (drive, credentials):
            folder = archive_destination(drive, credentials)
            print("Private Payments folder is ready.")
            if args.folder_only:
                return
            archived = 0
            with Session() as db:
                candidates = db.query(Payment).filter(
                    Payment.status == "approved",
                    Payment.upi_utr.is_not(None),
                    Payment.upi_proof.is_not(None),
                    Payment.upi_drive_file_id.is_(None),
                )
                ids = [
                    payment_id for (payment_id,) in candidates.with_entities(Payment.id)
                ]
                for payment_id in ids:
                    payment = (
                        candidates.filter(Payment.id == payment_id)
                        .with_for_update()
                        .first()
                    )
                    if payment is None:
                        db.rollback()
                        continue
                    payment.upi_drive_file_id = archive_receipt(drive, folder, payment)
                    db.commit()
                    archived += 1
            print(f"Archived {archived} approved receipts.")
    except ArchiveUnavailable as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
