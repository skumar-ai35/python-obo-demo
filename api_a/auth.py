from fastapi import Header, HTTPException

from api_a.config import settings
from shared.token_validation import (
    TokenValidationError,
    log_decoded_token,
    validate_access_token,
)


def get_incoming_user_token(authorization: str = Header(default="")) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    token = authorization.split(" ", 1)[1].strip()
    print("[API A] Incoming user access token:")
    print(token)
    log_decoded_token("API A incoming user token", token)
    return token


def validate_incoming_token(token: str) -> dict:
    try:
        return validate_access_token(
            token=token,
            authority=settings.authority.format(tenant_id=settings.tenant_id),
            expected_audience=settings.expected_audience,
            tenant_id=settings.tenant_id,
        )
    except TokenValidationError as ex:
        raise HTTPException(status_code=401, detail=str(ex)) from ex
