"""
Service-to-service auth and admin-route gating. rag-service is internal:
only api-service (and the developer seed scripts) may call it. Duplicated per
service by design — no shared package between services.
"""

import hmac
import os

from fastapi import Header, HTTPException

INTERNAL_API_TOKEN = os.environ.get("INTERNAL_API_TOKEN", "")
# Fail CLOSED: a missing secret must stop the service from starting, never
# silently disable auth (one typo in a deploy flag would otherwise expose
# every internal route to the internet).
if not INTERNAL_API_TOKEN:
    raise RuntimeError("INTERNAL_API_TOKEN is not set — refusing to start without service auth.")

# Content-writing / tooling routes (upserts, deletes, eval, raw search) are
# only needed while seeding. Off unless explicitly enabled, so in production
# they don't exist at all except during a deliberate seeding window.
ADMIN_ROUTES_ENABLED = os.environ.get("ENABLE_ADMIN_ROUTES") == "1"


def require_internal_token(x_internal_token: str = Header(default="")) -> None:
    if not hmac.compare_digest(x_internal_token, INTERNAL_API_TOKEN):
        raise HTTPException(status_code=401, detail="unauthorized")


def require_admin_routes() -> None:
    if not ADMIN_ROUTES_ENABLED:
        raise HTTPException(status_code=404, detail="Not Found")
