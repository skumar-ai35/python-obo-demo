import os
import sys
from pathlib import Path

from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared.env import load_local_env


load_local_env()


class ApiAConfig(BaseModel):
    tenant_id: str = Field(os.getenv("TENANT_ID", "5b6424d8-0748-496d-997b-8fcdf4c717d9"))
    authority: str = Field(
        os.getenv("AUTHORITY", "https://login.microsoftonline.com/{tenant_id}")
    )
    client_id: str = Field(
        os.getenv("API_A_APP_ID", "ba2cb8f5-9cc8-4d0e-8597-e7d9dd5ab35b")
    )
    client_secret: str = Field(
        os.getenv("API_A_CLIENT_SECRET", "replace-with-api-a-secret")
    )
    expected_audience: str = Field(
        os.getenv("API_A_AUDIENCE", "api://ba2cb8f5-9cc8-4d0e-8597-e7d9dd5ab35b")
    )
    api_b_scope: str = Field(
        os.getenv(
            "API_B_SCOPE", "api://8351c558-13b8-4c3a-81f3-d83c0a1cd1a2/access_as_user"
        )
    )
    api_b_userinfo_url: str = Field(
        os.getenv("API_B_USERINFO_URL", "http://127.0.0.1:8002/userinfo")
    )


settings = ApiAConfig()
