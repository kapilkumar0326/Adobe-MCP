import time
import requests

from config import (
    ADOBE_CLIENT_ID,
    ADOBE_CLIENT_SECRET
)

TOKEN_URL = "https://ims-na1.adobelogin.com/ims/token/v3"

_token_cache = {}


def get_access_token(scopes: str):

    cache_key = scopes

    if cache_key in _token_cache:
        token_info = _token_cache[cache_key]

        if time.time() < token_info["expires_at"]:
            return token_info["access_token"]

    payload = {
        "grant_type": "client_credentials",
        "client_id": ADOBE_CLIENT_ID,
        "client_secret": ADOBE_CLIENT_SECRET,
        "scope": scopes
    }

    response = requests.post(
        TOKEN_URL,
        data=payload,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    access_token = data["access_token"]

    expires_at = time.time() + data.get("expires_in", 86400) - 60

    _token_cache[cache_key] = {
        "access_token": access_token,
        "expires_at": expires_at
    }

    return access_token