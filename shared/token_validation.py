from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import requests
from jose import jwt


class TokenValidationError(Exception):
    pass


def log_decoded_token(label: str, token: str) -> None:
    try:
        header = jwt.get_unverified_header(token)
        claims = jwt.get_unverified_claims(token)
    except Exception as ex:
        print(f"[TokenLog] Failed to decode {label}: {ex}")
        return

    print(f"[TokenLog] {label} header:")
    print(json.dumps(header, indent=2, sort_keys=True))
    print(f"[TokenLog] {label} claims:")
    print(json.dumps(claims, indent=2, sort_keys=True))


@lru_cache(maxsize=16)
def _get_openid_config(authority: str) -> dict[str, Any]:
    url = authority.rstrip("/") + "/v2.0/.well-known/openid-configuration"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


@lru_cache(maxsize=16)
def _get_jwks(jwks_uri: str) -> dict[str, Any]:
    response = requests.get(jwks_uri, timeout=10)
    response.raise_for_status()
    return response.json()


def validate_access_token(
    token: str,
    authority: str,
    expected_audience: str,
    tenant_id: str,
) -> dict[str, Any]:
    try:
        openid_cfg = _get_openid_config(authority)
        jwks = _get_jwks(openid_cfg["jwks_uri"])

        unverified_header = jwt.get_unverified_header(token)
        algorithm = unverified_header.get("alg")
        if not algorithm:
            raise TokenValidationError("Token header missing 'alg'.")

        kid = unverified_header.get("kid")
        if not kid:
            raise TokenValidationError("Token header missing 'kid'.")

        key = next((k for k in jwks["keys"] if k.get("kid") == kid), None)
        if not key:
            raise TokenValidationError("No matching signing key found for token.")
        signing_key = {**key, "alg": algorithm}

        accepted_issuers = [
            f"https://login.microsoftonline.com/{tenant_id}/v2.0",
            f"https://sts.windows.net/{tenant_id}/",
        ]

        claims = jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            audience=expected_audience,
            issuer=accepted_issuers,
            options={"verify_at_hash": False},
        )

        return claims
    except Exception as ex:
        if isinstance(ex, TokenValidationError):
            raise
        raise TokenValidationError(f"Access token validation failed: {ex}") from ex
