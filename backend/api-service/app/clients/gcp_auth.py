"""
Google-signed identity tokens for calling other Cloud Run services.

In production, rag-service only accepts requests carrying a Google ID token
from api-service's own service account (Cloud Run IAM, "--no-allow-
unauthenticated"). That's a second lock on top of X-Internal-Token: a leaked
shared token alone is no longer enough. Off locally (USE_GCP_ID_TOKEN unset),
where there's no Google metadata server to mint tokens.
"""

import os
import threading
import time

USE_GCP_ID_TOKEN = os.environ.get("USE_GCP_ID_TOKEN") == "1"
_REFRESH_AFTER_SECONDS = 45 * 60  # Google ID tokens live 60 minutes

_cache: dict[str, tuple[str, float]] = {}
_lock = threading.Lock()


def id_token_headers(audience: str) -> dict[str, str]:
    """Authorization header for a call to the Cloud Run service at
    `audience` (its URL), or {} when ID tokens are disabled."""
    if not USE_GCP_ID_TOKEN:
        return {}
    with _lock:
        token, fetched_at = _cache.get(audience, ("", 0.0))
        if not token or time.time() - fetched_at > _REFRESH_AFTER_SECONDS:
            import google.auth.transport.requests
            import google.oauth2.id_token

            token = google.oauth2.id_token.fetch_id_token(google.auth.transport.requests.Request(), audience)
            _cache[audience] = (token, time.time())
    return {"Authorization": f"Bearer {token}"}
