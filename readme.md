# HireMe AI

Interactive AI portfolio — a small AI product, not a static site. See [docs/architecture.md](docs/architecture.md).

## Services
| Service | Path | Port | Stack |
|---|---|---|---|
| frontend | `frontend/` | 5173 | Vue 3 + Vite + Router + Pinia + Tailwind |
| backend-api | `services/backend-api/` | 8000 | FastAPI |
| rag-service | `services/rag-service/` | 8001 | FastAPI + pgvector |

## Local development
\`\`\`bash
# Frontend
cd frontend && npm install && npm run dev

# Backend services (each in its own venv)
cd services/backend-api && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000
cd services/rag-service && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8001

# Or everything via Docker
cd infra && docker compose up --build
\`\`\`

## Status
Week 1 — project scaffolding only. See architecture doc for the build sequence.
