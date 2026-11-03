from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import portfolio, retrieval, chat, eval as eval_routes
from app.services.embeddings import _get_model

app = FastAPI(title="HireMe AI — RAG Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(portfolio.router)
app.include_router(retrieval.router)
app.include_router(chat.router)
app.include_router(eval_routes.router)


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