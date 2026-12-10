"""Minimal Dataverse auth for headless hosts: MSAL device-code sign-in with a local token cache.

The cache file lives in .dataverse/ (gitignored). A refresh token is reused to get tokens
for any Dataverse resource (global discovery or an org URL) without signing in again.
"""
import json
import os
import sys
from pathlib import Path

import msal

CLIENT_ID = os.environ.get("DV_PUBLIC_CLIENT_ID", "0c412cc3-0dd6-449b-987f-05b053db9457")  # Dataverse CLI public client
AUTHORITY = "https://login.microsoftonline.com/" + os.environ.get("TENANT_ID", "organizations")
CACHE_DIR = Path(os.environ.get("DATAVERSE_TOKEN_CACHE_DIR", Path(__file__).resolve().parent.parent / ".dataverse"))
CACHE_FILE = CACHE_DIR / "msal_cache.json"


def _app(client_id=None):
    CACHE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    (CACHE_DIR / ".gitignore").write_text("*\n")
    cache = msal.SerializableTokenCache()
    if CACHE_FILE.exists():
        cache.deserialize(CACHE_FILE.read_text())
    app = msal.PublicClientApplication(client_id or CLIENT_ID, authority=AUTHORITY, token_cache=cache)
    return app, cache


def _save(cache):
    if cache.has_state_changed:
        CACHE_FILE.write_text(cache.serialize())
        os.chmod(CACHE_FILE, 0o600)


def get_token(resource: str) -> str:
    """Return an access token for a Dataverse resource URL, signing in with device code if needed."""
    return get_token_for_scopes([resource.rstrip("/") + "/user_impersonation"])


def get_token_for_scopes(scope, client_id=None) -> str:
    """Return an access token for the given scopes, signing in with device code if needed."""
    app, cache = _app(client_id)
    result = None
    for account in app.get_accounts():
        result = app.acquire_token_silent(scope, account=account)
        if result:
            break
    if not result:
        flow = app.initiate_device_flow(scopes=scope)
        if "user_code" not in flow:
            raise RuntimeError(json.dumps(flow, indent=2))
        print(flow["message"], flush=True)
        result = app.acquire_token_by_device_flow(flow)
    _save(cache)
    if "access_token" not in result:
        raise RuntimeError(f"{result.get('error')}: {result.get('error_description')}")
    return result["access_token"]


if __name__ == "__main__":
    print(get_token(sys.argv[1] if len(sys.argv) > 1 else "https://globaldisco.crm.dynamics.com")[:20] + "... OK")
