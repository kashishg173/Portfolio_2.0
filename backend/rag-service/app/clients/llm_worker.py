import os

import httpx

from app.clients.gcp_auth import id_token_headers

LLM_WORKER_URL = os.environ.get("LLM_WORKER_URL", "http://localhost:8002")
INTERNAL_API_TOKEN = os.environ.get("INTERNAL_API_TOKEN", "")


class BudgetExhausted(Exception):
    """The global daily Gemini budget is spent."""


class LLMUnavailable(Exception):
    """llm-worker or Gemini failed / timed out."""


def generate_answer(question: str, context_chunks: list[str]) -> str:
    """Calls llm-worker-service's internal API — rag-service never talks to
    the LLM provider directly, keeping the two services independently
    deployable (and making the later swap to Pub/Sub a change in this one
    function, not a rewrite of retrieval or prompt logic)."""
    try:
        headers = {"X-Internal-Token": INTERNAL_API_TOKEN, **id_token_headers(LLM_WORKER_URL)}
        with httpx.Client(base_url=LLM_WORKER_URL, timeout=25.0, headers=headers) as client:
            response = client.post(
                "/internal/generate",
                json={"question": question, "context_chunks": context_chunks},
            )
    except Exception as exc:  # network errors, or failing to mint an ID token
        raise LLMUnavailable(str(exc)) from exc

    if response.status_code == 429:
        raise BudgetExhausted()
    if response.is_error:
        raise LLMUnavailable(f"llm-worker returned {response.status_code}")
    return response.json()["answer"]
