import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.limits import LimitsMiddleware
from app.routes import projects, chat

# API docs only when explicitly enabled (local dev). In production they'd
# hand attackers a map of every endpoint.
_docs = os.environ.get("ENABLE_API_DOCS") == "1"
app = FastAPI(
    title="HireMe AI — API Service",
    docs_url="/docs" if _docs else None,
    redoc_url=None,
    openapi_url="/openapi.json" if _docs else None,
)

# Comma-separated list of exact site origins, e.g.
# "https://kashish.dev,https://www.kashish.dev". Never "*".
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    max_age=600,
)

# Added last = runs first: oversized requests are refused before CORS or
# routing do any work, and every response gets the security headers.
app.add_middleware(LimitsMiddleware)

app.include_router(projects.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "api-service"}
