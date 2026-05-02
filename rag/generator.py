"""LLM response generation module using Ollama."""

import json
import requests
from config import OLLAMA_BASE_URL, LLM_MODEL, SYSTEM_PROMPT


def generate_answer(query: str, context_chunks: list, stream: bool = False):
    """
    Generate an answer using the local LLM.

    Args:
        query: The user's question.
        context_chunks: List of relevant text chunks.
        stream: If True, return a generator yielding tokens.

    Returns:
        Complete answer string  (stream=False)
        Generator of token strings (stream=True)
    """
    context = "\n\n---\n\n".join(context_chunks) if context_chunks else (
        "No relevant information found."
    )

    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {query}\n\n"
        f"Answer:"
    )

    if stream:
        return _stream_response(prompt)
    return _generate_response(prompt)


def _generate_response(prompt: str) -> str:
    """Generate a complete (non-streamed) response."""
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/generate",
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3, "top_p": 0.9, "num_predict": 512},
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["response"]


def _stream_response(prompt: str):
    """Yield response tokens one-by-one."""
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/generate",
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": True,
            "options": {"temperature": 0.3, "top_p": 0.9, "num_predict": 512},
        },
        stream=True,
        timeout=120,
    )
    resp.raise_for_status()

    for line in resp.iter_lines():
        if line:
            data = json.loads(line)
            if "response" in data:
                yield data["response"]
            if data.get("done", False):
                break
