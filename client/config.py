import os
import sys
from pathlib import Path

from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared.env import load_local_env


load_local_env()


class ClientConfig(BaseModel):
    tenant_id: str = Field(os.getenv("TENANT_ID", "5b6424d8-0748-496d-997b-8fcdf4c717d9"))
    authority: str = Field(
        os.getenv("AUTHORITY", "https://login.microsoftonline.com/{tenant_id}")
    )
    client_id: str = Field(
        os.getenv("CLIENT_APP_ID", "795ae24e-b105-4a70-8142-8bebeeb2e635")
    )
    api_a_scope: str = Field(
        os.getenv(
            "API_A_SCOPE", "api://ba2cb8f5-9cc8-4d0e-8597-e7d9dd5ab35b/access_as_user"
        )
    )
    api_a_base_url: str = Field(os.getenv("API_A_BASE_URL", "http://127.0.0.1:8001"))


settings = ClientConfig()
