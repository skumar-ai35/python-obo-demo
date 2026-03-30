from fastapi import Depends, FastAPI, HTTPException

from api_a.auth import get_incoming_user_token, validate_incoming_token
from api_a.obo_service import acquire_obo_token, call_api_b

app = FastAPI(title="API A - OBO Middle Tier", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "api_a"}


@app.get("/relay")
def relay(user_token: str = Depends(get_incoming_user_token)) -> dict:
    user_claims = validate_incoming_token(user_token)

    try:
        obo_token = acquire_obo_token(user_token)
        api_b_response = call_api_b(obo_token)
    except RuntimeError as ex:
        raise HTTPException(status_code=502, detail=str(ex)) from ex

    return {
        "message": "API A successfully performed OBO and called API B",
        "incoming_user": {
            "sub": user_claims.get("sub"),
            "oid": user_claims.get("oid"),
            "preferred_username": user_claims.get("preferred_username"),
        },
        "api_b_result": api_b_response,
    }