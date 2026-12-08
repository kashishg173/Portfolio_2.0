"""
Service-to-service auth. rag-service is internal: only api-service (and the
developer scripts) may call it. Duplicated per service by design — no shared
package between services.
"""

import hmac
import os

from fastapi import Header, HTTPException

INTERNAL_API_TOKEN = os.environ.get("INTERNAL_API_TOKEN", "")


def require_internal_token(x_internal_token: str = Header(default="")) -> None:
    """Skipped when no token is configured (bare local runs); always set
    INTERNAL_API_TOKEN in deploys."""
    if INTERNAL_API_TOKEN and not hmac.compare_digest(x_internal_token, INTERNAL_API_TOKEN):
        raise HTTPException(status_code=401, detail="unauthorized")
