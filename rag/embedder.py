"""Embedding module using Ollama's nomic-embed-text model."""

import requests
from config import OLLAMA_BASE_URL, EMBEDDING_MODEL


def get_embedding(text: str, prefix: str = "search_document") -> list:
    """
    Generate embedding for a single text via Ollama.

    nomic-embed-text expects a task prefix:
      - "search_document" for indexing
      - "search_query"    for querying
    """
    prefixed = f"{prefix}: {text}"

    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/embed",
        json={"model": EMBEDDING_MODEL, "input": prefixed},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["embeddings"][0]


def get_embeddings_batch(texts: list, prefix: str = "search_document",
                         batch_size: int = 50) -> list:
    """
    Generate embeddings for a list of texts using Ollama batch API.

    Sends up to `batch_size` texts per request for much faster processing.
    """
    all_embeddings = []
    prefixed = [f"{prefix}: {t}" for t in texts]

    for i in range(0, len(prefixed), batch_size):
        batch = prefixed[i : i + batch_size]
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/embed",
            json={"model": EMBEDDING_MODEL, "input": batch},
            timeout=300,
        )
        resp.raise_for_status()
        all_embeddings.extend(resp.json()["embeddings"])

    return all_embeddings
