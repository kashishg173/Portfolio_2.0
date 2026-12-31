# Personal Portfolio Website

Interactive AI portfolio with a RAG-backed "Ask Kashish" chat assistant. Vue 3 frontend, FastAPI services (api, rag, llm-worker), Postgres/pgvector, Redis, Gemini.

## Run

Each service needs its `.env` (copy from the `.env.example` beside it; llm-worker needs `GEMINI_API_KEY`).

```bash
# Start everything (from repo root)
docker compose -f infra/docker-compose.yaml up --build -d

# First run only: create schema, seed content, embed
docker compose -f infra/docker-compose.yaml exec rag-service alembic upgrade head
cd backend/rag-service && source .venv/bin/activate
python -m scripts.seed_portfolio && python -m scripts.embed_documents
```

Open http://localhost:5173.

Stop: `docker compose -f infra/docker-compose.yaml down`
