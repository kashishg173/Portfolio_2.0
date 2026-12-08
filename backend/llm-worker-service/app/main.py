from dotenv import load_dotenv

load_dotenv()

import os

from fastapi import FastAPI

from app.routes import generate

# API docs are off unless explicitly enabled (local dev only).
_docs = os.environ.get("ENABLE_API_DOCS") == "1"
app = FastAPI(
    title="HireMe AI — LLM Worker",
    docs_url="/docs" if _docs else None,
    redoc_url=None,
    openapi_url="/openapi.json" if _docs else None,
)

app.include_router(generate.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "llm-worker"}
