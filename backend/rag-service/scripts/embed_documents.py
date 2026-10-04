"""
One-time backfill: computes embeddings for every portfolio_documents row
that doesn't have one yet, using the free, local sentence-transformers model
(no API key, no per-call cost). Run with:

    cd backend/rag-service
    source .venv/bin/activate
    python -m scripts.embed_documents

Safe to re-run: only rows where `embedding IS NULL` are processed, so
already-embedded rows are left untouched.
"""

from dotenv import load_dotenv

load_dotenv()

from sentence_transformers import SentenceTransformer
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import PortfolioDocument
from app.models.portfolio import EMBEDDING_DIM

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def run():
    print(f"Loading embedding model: {MODEL_NAME} (first run downloads ~90MB, cached after)")
    model = SentenceTransformer(MODEL_NAME)

    assert model.get_sentence_embedding_dimension() == EMBEDDING_DIM, (
        f"Model produces {model.get_sentence_embedding_dimension()}-dim vectors, "
        f"but the schema expects {EMBEDDING_DIM}. Check app/models/portfolio.py."
    )

    db = SessionLocal()
    try:
        documents = db.scalars(
            select(PortfolioDocument).where(PortfolioDocument.embedding.is_(None))
        ).all()

        if not documents:
            print("Nothing to do — every document already has an embedding.")
            return

        print(f"Embedding {len(documents)} document(s)...")

        texts = [doc.content for doc in documents]
        vectors = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

        for doc, vector in zip(documents, vectors):
            doc.embedding = vector.tolist()
            print(f"  embedded: {doc.title}")

        db.commit()
        print(f"\nDone. {len(documents)} document(s) embedded.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
