from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI

from app.routes import generate

app = FastAPI(title="HireMe AI — LLM Worker")

app.include_router(generate.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "llm-worker"}
