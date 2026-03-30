# Python OBO Demo (Microsoft Entra ID)

This project is a minimal but complete Proof of Concept for the OAuth 2.0 On-Behalf-Of (OBO) flow using:

- Python 3.11+
- FastAPI + Uvicorn
- MSAL for Python
- Microsoft Entra ID

## Architecture

1. **Client App** (`client/client_app.py`)
   - Authenticates a user with Microsoft Entra ID (device code flow).
   - Requests an access token for **API A**.
   - Calls `API A /relay` with that token.
2. **API A** (`api_a/main.py`)
   - Validates incoming token for API A audience.
   - Performs OBO token exchange using `acquire_token_on_behalf_of`.
   - Calls **API B** with delegated token.
3. **API B** (`api_b/main.py`)
   - Validates delegated token for API B audience.
   - Returns identity claims.

## Project Structure 

```text
python-obo-demo/
  client/
    client_app.py
    config.py
  api_a/
    main.py
    obo_service.py
    auth.py
    config.py
  api_b/
    main.py
    auth.py
    config.py
  shared/
    token_validation.py
  requirements.txt
  README.md
```

## Prerequisites

- Python 3.11+
- Azure tenant with permission to create app registrations
- Ability to grant admin consent (or get consent from admin)

## Install

```bash
cd python-obo-demo
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

Set these before running. A sample file is included at `.env.sample`.

```powershell
$env:TENANT_ID="<your-tenant-id-guid>"
$env:AUTHORITY="https://login.microsoftonline.com/{tenant_id}"

$env:CLIENT_APP_ID="<client-app-app-id>"
$env:API_A_APP_ID="<api-a-app-id>"
$env:API_B_APP_ID="<api-b-app-id>"

$env:API_A_CLIENT_SECRET="<api-a-client-secret>"

$env:API_A_AUDIENCE="api://<api-a-app-id>"
$env:API_B_AUDIENCE="api://<api-b-app-id>"

$env:API_A_SCOPE="api://<api-a-app-id>/access_as_user"
$env:API_B_SCOPE="api://<api-b-app-id>/access_as_user"

$env:API_A_BASE_URL="http://127.0.0.1:8001"
$env:API_B_USERINFO_URL="http://127.0.0.1:8002/userinfo"
```

## Microsoft Entra ID Setup

### 1) Register API B (downstream API)

1. Go to **Microsoft Entra ID -> App registrations -> New registration**.
2. Name: `obo-demo-api-b`.
3. Supported account types: your tenant (single tenant recommended for demo).
4. Save the **Application (client) ID** as `API_B_APP_ID`.
5. Go to **Expose an API**:
   - Set Application ID URI: `api://<API_B_APP_ID>`
   - Add scope:
     - Scope name: `access_as_user`
     - Who can consent: Admins and users
     - Admin consent display name: `Access API B as user`
     - State: Enabled

### 2) Register API A (middle-tier API)

1. Create app registration: `obo-demo-api-a`.
2. Save Application ID as `API_A_APP_ID`.
3. **Expose an API**:
   - Set Application ID URI: `api://<API_A_APP_ID>`
   - Add scope `access_as_user` (same pattern as API B).
4. **Certificates & secrets**:
   - Create client secret.
   - Save value as `API_A_CLIENT_SECRET`.
5. **API permissions**:
   - Add permission -> APIs my organization uses -> select `obo-demo-api-b`.
   - Delegated permissions -> select `access_as_user`.
   - Click **Grant admin consent** for tenant.

### 3) Register Client App

1. Create app registration: `obo-demo-client`.
2. Save Application ID as `CLIENT_APP_ID`.
3. **Authentication**:
   - Enable **Allow public client flows** (for device code flow).
4. **API permissions**:
   - Add permission -> APIs my organization uses -> select `obo-demo-api-a`.
   - Delegated permissions -> select `access_as_user`.
   - Grant admin consent.

### 4) Token audience and scope mapping

- Client asks for: `api://<API_A_APP_ID>/access_as_user`
- API A validates audience: `api://<API_A_APP_ID>`
- API A OBO asks for: `api://<API_B_APP_ID>/access_as_user`
- API B validates audience: `api://<API_B_APP_ID>`

## Run the Demo Locally

Open 3 terminals from `python-obo-demo`.

### Terminal 1: Start API B

```bash
uvicorn api_b.main:app --host 127.0.0.1 --port 8002 --reload
```

### Terminal 2: Start API A

```bash
uvicorn api_a.main:app --host 127.0.0.1 --port 8001 --reload
```

### Terminal 3: Run client

```bash
python client/client_app.py
```

## Expected Demo Flow

1. Client prints device code and verification URL.
2. User signs in.
3. Client receives token scoped to API A.
4. Client calls API A `/relay`.
5. API A validates token.
6. API A executes OBO token exchange for API B scope.
7. API A calls API B `/userinfo` with delegated token.
8. API B validates token and returns user claims.
9. API A returns API B response to client.

## Example Terminal Output

```text
[Client] Acquiring user token for API A scope...
[Client] Device Code Flow started.
[Client] Open this URL and enter the code: https://microsoft.com/devicelogin
[Client] User code: ABCD-EFGH
[Client] Calling API A /relay endpoint...
[Client] API A responded with status 200
[Client] Final response:
{
  "message": "API A successfully performed OBO and called API B",
  "incoming_user": {
    "sub": "AAAAAAAAAAAAAAAAAAAA",
    "oid": "11111111-2222-3333-4444-555555555555",
    "preferred_username": "alice@contoso.com"
  },
  "api_b_result": {
    "sub": "AAAAAAAAAAAAAAAAAAAA",
    "oid": "11111111-2222-3333-4444-555555555555",
    "preferred_username": "alice@contoso.com",
    "aud": "api://33333333-3333-3333-3333-333333333333",
    "iss": "https://login.microsoftonline.com/<tenant-id>/v2.0"
  }
}
```

## Notes and Troubleshooting

- `invalid_grant` during OBO usually means missing consent/permissions between API A and API B.
- `401` with audience error means token was issued for wrong API.
- Ensure all three app registrations are in the same tenant for this POC.
- If you prefer authorization code flow for client, replace device code section in `client/client_app.py`.