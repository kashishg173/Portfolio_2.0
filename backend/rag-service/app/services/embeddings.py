"""
Shared embedding model, loaded once per process (not per-request) and reused
across every call. Loading the model is relatively slow (reads weights from
disk/cache), so doing it per-request would add that cost to every single
chat message.
"""

from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_text(text: str) -> list[float]:
    """Embeds a single piece of text (e.g. an incoming chat query) using the
    same model used to embed portfolio_documents, so the vectors are
    comparable to each other."""
    model = _get_model()
    vector = model.encode(text, convert_to_numpy=True)
    return vector.tolist()
