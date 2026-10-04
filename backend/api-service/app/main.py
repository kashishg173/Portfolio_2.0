from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import projects

app = FastAPI(title="HireMe AI — API Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "api-service"}
