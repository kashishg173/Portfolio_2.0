import os

from fastapi import Depends, FastAPI

from app.routes import portfolio, retrieval, chat, eval as eval_routes
from app.security import require_admin_routes, require_internal_token
from app.services.embeddings import _get_model

# Internal service: no CORS (browsers never call it directly — api-service
# is the only public entry point). API docs only when explicitly enabled.
_docs = os.environ.get("ENABLE_API_DOCS") == "1"
app = FastAPI(
    title="HireMe AI — RAG Service",
    docs_url="/docs" if _docs else None,
    redoc_url=None,
    openapi_url="/openapi.json" if _docs else None,
)

_internal = [Depends(require_internal_token)]
_admin = [Depends(require_internal_token), Depends(require_admin_routes)]
app.include_router(portfolio.router, dependencies=_internal)  # write routes there are admin-gated individually
app.include_router(chat.router)  # guarded on its own router
# Tooling-only routers: 404 unless ENABLE_ADMIN_ROUTES=1 (seeding windows).
app.include_router(retrieval.router, dependencies=_admin)
app.include_router(eval_routes.router, dependencies=_admin)


@app.on_event("startup")
def warm_embedding_model():
    """
    Loads the sentence-transformers model once at process startup instead of
    lazily on first use. Measured at ~11s cold (disk read + a Hugging Face
    Hub check) — without this, whichever request happens to be first after a
    container (re)start pays that full cost on top of its own work, which can
    push it past client-side timeouts (this is why eval runs were seeing the
    FIRST question time out, every time, right after a restart — not a
    retrieval or scoring bug).
    """
    _get_model()


@app.get("/health")
def health():
    return {"status": "ok", "service": "rag-service"}