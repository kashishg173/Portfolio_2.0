from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="HireMe AI — RAG Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins = ["https://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "sevice": "rag-service"}