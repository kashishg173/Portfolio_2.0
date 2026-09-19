from fastapi import FastAPI

app = FastAPI(title="HireMe AI — LLM Worker")

@app.get("/health")
def health():
    return {"status": "ok", "service": "llm-worker"}
