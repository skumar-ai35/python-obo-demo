from fastapi import Depends, FastAPI

from api_b.auth import get_bearer_claims

app = FastAPI(title="API B - OBO Resource API", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "api_b"}


@app.get("/userinfo")
def userinfo(claims: dict = Depends(get_bearer_claims)) -> dict:
    return {
        "sub": claims.get("sub"),
        "oid": claims.get("oid"),
        "preferred_username": claims.get("preferred_username"),
        "aud": claims.get("aud"),
        "iss": claims.get("iss"),
    }