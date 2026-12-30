import hashlib
import hmac
import os

import requests
from fastapi import HTTPException


def key_id():
    return os.getenv("RAZORPAY_KEY_ID", "")


def key_secret():
    return os.getenv("RAZORPAY_KEY_SECRET", "")


def enabled():
    return bool(key_id() and key_secret())


def valid_signature(payload, signature, secret):
    if not secret or not signature or not signature.isascii():
        return False
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def gateway_request(method, path, **kwargs):
    if not enabled():
        raise HTTPException(503, "Razorpay checkout has not been configured.")
    try:
        response = requests.request(
            method,
            "https://api.razorpay.com/v1/" + path,
            auth=(key_id(), key_secret()),
            timeout=10,
            **kwargs,
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as error:
        raise HTTPException(
            502, "Could not reach Razorpay. Try again shortly."
        ) from error
