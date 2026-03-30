from fastapi import Header, HTTPException

from api_b.config import settings
from shared.token_validation import (
    TokenValidationError,
    log_decoded_token,
    validate_access_token,
)


def get_bearer_claims(authorization: str = Header(default="")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = authorization.split(" ", 1)[1].strip()
    print("[API B] Incoming bearer token:")
    print(token)
    log_decoded_token("API B incoming bearer token", token)
    try:
        return validate_access_token(
            token=token,
            authority=settings.authority.format(tenant_id=settings.tenant_id),
            expected_audience=settings.expected_audience,
            tenant_id=settings.tenant_id,
        )
    except TokenValidationError as ex:
        raise HTTPException(status_code=401, detail=str(ex)) from ex
