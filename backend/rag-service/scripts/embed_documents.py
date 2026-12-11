"""
One-time backfill: computes embeddings for every portfolio_documents row
that doesn't have one yet, using the free, local sentence-transformers model
(no API key, no per-call cost). Run with:

    cd backend/rag-service
    source .venv/bin/activate
    RAG_SERVICE_URL=http://localhost:8001 python -m scripts.embed_documents

Talks to rag-service over HTTP rather than opening its own DB session —
rag-service is the sole owner of the database, including for tooling like
this (see docs/build-plan.md). Defaults to http://localhost:8001.

Safe to re-run: only rows the API reports as unembedded are processed, so
already-embedded rows are left untouched.
"""

import os

import httpx
from sentence_transformers import SentenceTransformer

RAG_SERVICE_URL = os.environ.get("RAG_SERVICE_URL", "http://localhost:8001")
# Must match rag-service's INTERNAL_API_TOKEN (compose default for local dev).
AUTH_HEADERS = {"X-Internal-Token": os.environ.get("INTERNAL_API_TOKEN", "dev-internal-token")}
# Against the deployed (IAM-protected) rag-service, also send your Google
# identity: export ID_TOKEN=$(gcloud auth print-identity-token)
if os.environ.get("ID_TOKEN"):
    AUTH_HEADERS["Authorization"] = f"Bearer {os.environ['ID_TOKEN']}"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384  # must match app/models/portfolio.py's EMBEDDING_DIM


def run():
    print(f"Loading embedding model: {MODEL_NAME} (first run downloads ~90MB, cached after)")
    model = SentenceTransformer(MODEL_NAME)

    assert model.get_sentence_embedding_dimension() == EMBEDDING_DIM, (
        f"Model produces {model.get_sentence_embedding_dimension()}-dim vectors, "
        f"but the schema expects {EMBEDDING_DIM}. Check app/models/portfolio.py."
    )

    with httpx.Client(base_url=RAG_SERVICE_URL, timeout=30.0, headers=AUTH_HEADERS) as client:
        response = client.get("/internal/portfolio/documents/unembedded")
        response.raise_for_status()
        documents = response.json()

        if not documents:
            print("Nothing to do — every document already has an embedding.")
            return

        print(f"Embedding {len(documents)} document(s)...")

        texts = [doc["content"] for doc in documents]
        vectors = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

        for doc, vector in zip(documents, vectors):
            response = client.put(
                f"/internal/portfolio/documents/{doc['id']}/embedding",
                json={"embedding": vector.tolist()},
            )
            response.raise_for_status()
            print(f"  embedded: {doc['title']}")

    print(f"\nDone. {len(documents)} document(s) embedded.")


if __name__ == "__main__":
    run()
