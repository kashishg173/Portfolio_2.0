from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import portfolio, retrieval, chat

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


@app.get("/health")
def health():
    return {"status": "ok", "service": "rag-service"}