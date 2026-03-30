import os
import sys
from pathlib import Path

from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared.env import load_local_env


load_local_env()


class ApiBConfig(BaseModel):
    tenant_id: str = Field(os.getenv("TENANT_ID", "5b6424d8-0748-496d-997b-8fcdf4c717d9"))
    authority: str = Field(
        os.getenv("AUTHORITY", "https://login.microsoftonline.com/{tenant_id}")
    )
    client_id: str = Field(
        os.getenv("API_B_APP_ID", "8351c558-13b8-4c3a-81f3-d83c0a1cd1a2")
    )
    expected_audience: str = Field(
        os.getenv("API_B_AUDIENCE", "api://8351c558-13b8-4c3a-81f3-d83c0a1cd1a2")
    )


settings = ApiBConfig()
