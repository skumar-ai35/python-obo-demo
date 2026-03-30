from __future__ import annotations

import json

import msal
import requests

from config import settings
from shared.token_validation import log_decoded_token


def acquire_user_token_for_api_a() -> str:
    app = msal.PublicClientApplication(
        client_id=settings.client_id,
        authority=settings.authority.format(tenant_id=settings.tenant_id),
    )

    flow = app.initiate_device_flow(scopes=[settings.api_a_scope])
    if "user_code" not in flow:
        raise RuntimeError(f"Failed to create device flow: {flow}")

    print("[Client] Device Code Flow started.")
    print("[Client] Open this URL and enter the code:", flow.get("verification_uri"))
    print("[Client] User code:", flow.get("user_code"))

    result = app.acquire_token_by_device_flow(flow)

    if "access_token" not in result:
        error = result.get("error", "unknown_error")
        error_description = result.get("error_description", "No description")
        raise RuntimeError(f"Authentication failed: {error} - {error_description}")

    return result["access_token"]


def call_api_a(user_access_token: str) -> dict:
    url = settings.api_a_base_url.rstrip("/") + "/relay"
    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {user_access_token}"},
        timeout=20,
    )

    print(f"[Client] API A responded with status {response.status_code}")
    if response.status_code != 200:
        raise RuntimeError(f"API A error: {response.text}")

    return response.json()


def main() -> None:
    print("[Client] Acquiring user token for API A scope...")
    token = acquire_user_token_for_api_a()
    print("[Client] Access token for API A:")
    print(token)
    log_decoded_token("Client token for API A", token)

    print("[Client] Calling API A /relay endpoint...")
    result = call_api_a(token)

    print("[Client] Final response:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
