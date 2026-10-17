import os

import httpx

LLM_WORKER_URL = os.environ.get("LLM_WORKER_URL", "http://localhost:8002")


def generate_answer(question: str, context_chunks: list[str]) -> str:
    """Calls llm-worker-service's internal API — rag-service never talks to
    the LLM provider directly, keeping the two services independently
    deployable (and making the later swap to Pub/Sub a change in this one
    function, not a rewrite of retrieval or prompt logic)."""
    with httpx.Client(base_url=LLM_WORKER_URL, timeout=30.0) as client:
        response = client.post(
            "/internal/generate",
            json={"question": question, "context_chunks": context_chunks},
        )
        response.raise_for_status()
        return response.json()["answer"]
