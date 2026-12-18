import requests
import json
from auth import get_access_token

from config import (
    ADOBE_CLIENT_ID,
    ADOBE_ORG_ID,
    GLOBAL_COMPANY_ID,
    ANALYTICS_SCOPES,
    LAUNCH_SCOPES
)


class AdobeClient:

    def __init__(self, service="analytics"):

        self.client_id = ADOBE_CLIENT_ID

        service = service.lower()

        # ---------------------------------------
        # Select OAuth Scope
        # ---------------------------------------

        if service == "launch":
            scopes = LAUNCH_SCOPES
        else:
            scopes = ANALYTICS_SCOPES

        token = get_access_token(scopes)



        # ------------------------------------------------------------------
        # Common headers
        # ------------------------------------------------------------------

        self.headers = {
            "Authorization": f"Bearer {token}",
            "x-api-key": ADOBE_CLIENT_ID,
            "x-gw-ims-org-id": ADOBE_ORG_ID,
        }

        # ------------------------------------------------------------------
        # Analytics API
        # ------------------------------------------------------------------

        if service == "analytics":

            self.headers.update({
                "Accept": "application/json",
                "Content-Type": "application/json",
                "x-proxy-global-company-id": GLOBAL_COMPANY_ID
            })

        # ------------------------------------------------------------------
        # Launch (Reactor) API
        # ------------------------------------------------------------------

        else:

            self.headers.update({
                "Accept": "application/vnd.api+json;revision=1",
                "Content-Type": "application/vnd.api+json"
            })


    # GET
    # =======================================

    def get(self, url, headers=None):

        final_headers = self.headers.copy()

        if headers:
            final_headers.update(headers)

        response = requests.get(
            url,
            headers=final_headers,
            timeout=60
        )

        # Lightweight debug only
        print(
            f"[GET] {response.status_code} | {url} | {len(response.text)} bytes",
            flush=True
        )

        if response.status_code >= 400:
            print("\n========== ERROR ==========")
            print("Status :", response.status_code)
            print("Body   :", response.text)
            print("===========================\n")

        response.raise_for_status()

        return response.json()

    # =======================================
    # POST
    # =======================================

    def post(self, url, payload, headers=None):

        final_headers = self.headers.copy()

        if headers:
            final_headers.update(headers)

        response = requests.post(
            url,
            json=payload,
            headers=final_headers,
            timeout=60
        )

        print("\n================ POST ================")
        print("URL:", url)
        print("\nPAYLOAD:")
        print(json.dumps(payload, indent=2))
        print("\nSTATUS:", response.status_code)
        print("\nBODY:")
        try:
            print(json.dumps(response.json(), indent=2))
        except Exception:
            print(response.text)
        print("======================================\n")

        # Don't raise immediately
        if response.status_code >= 400:
            error = response.json()
            print(json.dumps(error, indent=2))
            return error

        return response.json()

    # =======================================
    # PATCH
    # =======================================

    def patch(self, url, payload, headers=None):

        final_headers = self.headers.copy()

        if headers:
            final_headers.update(headers)

        response = requests.patch(
            url,
            json=payload,
            headers=final_headers,
            timeout=60
        )

        print(f"\nPATCH : {url}")
        print("Status :", response.status_code)

        response.raise_for_status()

        return response.json()

    # =======================================
    # DELETE
    # =======================================

    def delete(self, url, headers=None):

        final_headers = self.headers.copy()

        if headers:
            final_headers.update(headers)

        response = requests.delete(
            url,
            headers=final_headers,
            timeout=60
        )

        print(f"\nDELETE : {url}")
        print("Status :", response.status_code)

        response.raise_for_status()

        # Successful DELETE calls return 204 with an empty body.
        if not response.content:
            return {}

        return response.json()