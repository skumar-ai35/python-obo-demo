from __future__ import annotations

import msal
import requests

from api_a.config import settings
from shared.token_validation import log_decoded_token


def acquire_obo_token(user_access_token: str) -> str:
    print("[API A] User token passed into OBO exchange:")
    print(user_access_token)
    log_decoded_token("API A user token entering OBO", user_access_token)

    app = msal.ConfidentialClientApplication(
        client_id=settings.client_id,
        client_credential=settings.client_secret,
        authority=settings.authority.format(tenant_id=settings.tenant_id),
    )

    result = app.acquire_token_on_behalf_of(
        user_assertion=user_access_token,
        scopes=[settings.api_b_scope],
    )

    if "access_token" not in result:
        error = result.get("error", "unknown_error")
        error_description = result.get("error_description", "No description")
        raise RuntimeError(f"OBO token acquisition failed: {error} - {error_description}")

    print("[API A] OBO access token for API B:")
    print(result["access_token"])
    log_decoded_token("API A OBO token for API B", result["access_token"])
    return result["access_token"]


def call_api_b(obo_access_token: str) -> dict:
    print("[API A] Sending OBO token to API B:")
    print(obo_access_token)
    log_decoded_token("API A token sent to API B", obo_access_token)

    response = requests.get(
        settings.api_b_userinfo_url,
        headers={"Authorization": f"Bearer {obo_access_token}"},
        timeout=20,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"API B call failed with status {response.status_code}: {response.text}"
        )

    return response.json()
