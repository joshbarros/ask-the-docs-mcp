from __future__ import annotations

import httpx

from app.config import settings
from app.retriever import retriever

SYSTEM = "Answer only from the provided context and cite the chunk id (e.g. [rag:1]) for every claim. Be concise."


def grounded_answer(question: str) -> str:
    hits = retriever.search(question, k=4)
    if not settings.llm_enabled:
        return _fallback(question, hits)

    ctx = "\n\n".join(f"[{h['id']}]\n{h['text']}" for h in hits)
    try:
        with httpx.Client(timeout=30) as client:
            resp = client.post(
                f"{settings.openrouter_base}/chat/completions",
                headers={"authorization": f"Bearer {settings.openrouter_api_key}", "content-type": "application/json"},
                json={
                    "model": settings.openrouter_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"},
                    ],
                    "temperature": 0.2,
                    "max_tokens": 400,
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
    except Exception as exc:  # noqa: BLE001
        return _fallback(question, hits) + f"\n\n(LLM unavailable: {type(exc).__name__})"


def _fallback(question: str, hits: list[dict]) -> str:
    if not hits:
        return "No relevant documents found."
    return "\n\n".join(f"[{h['id']}] {h['text']}" for h in hits)
