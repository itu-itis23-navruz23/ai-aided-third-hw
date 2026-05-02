"""Query classification and retrieval module."""

from config import TOP_K, PEOPLE, PLACES
from rag.vectorstore import VectorStore

# ---------- lookup helpers ----------
_PEOPLE_LOWER = {n.lower(): n for n in PEOPLE}
_PLACES_LOWER = {n.lower(): n for n in PLACES}
_ALL_ENTITIES = {**_PEOPLE_LOWER, **_PLACES_LOWER}

_PERSON_KW = {
    "who", "person", "people", "born", "died", "life", "biography",
    "scientist", "artist", "player", "singer", "inventor", "author",
    "famous for", "known for", "discover", "career",
}
_PLACE_KW = {
    "where", "located", "location", "place", "built", "tower",
    "wall", "mountain", "building", "monument", "landmark",
    "country", "city", "visit", "height", "architecture",
}


def _find_entities_in_query(query: str) -> list:
    """Return list of (original_name, type) for entities found in query."""
    q = query.lower()
    found = []
    for key, original in _PEOPLE_LOWER.items():
        if key in q:
            found.append((original, "person"))
    for key, original in _PLACES_LOWER.items():
        if key in q:
            found.append((original, "place"))
    return found


def classify_query(query: str):
    """
    Classify a query as 'person', 'place', or None (search both).
    """
    q = query.lower()

    has_person = any(name in q for name in _PEOPLE_LOWER)
    has_place = any(name in q for name in _PLACES_LOWER)

    if has_person and has_place:
        return None
    if has_person:
        return "person"
    if has_place:
        return "place"

    p_score = sum(1 for kw in _PERSON_KW if kw in q)
    l_score = sum(1 for kw in _PLACE_KW if kw in q)

    if p_score > l_score:
        return "person"
    if l_score > p_score:
        return "place"
    return None


def retrieve(query: str, vector_store: VectorStore,
             top_k: int = TOP_K) -> dict:
    """
    Retrieve relevant chunks for a query.

    Strategy:
      1. Detect specific entity names in query.
      2. If entities found → do targeted retrieval per entity,
         then merge results.
      3. Otherwise → fall back to semantic search with type filter.
    """
    query_type = classify_query(query)
    entities = _find_entities_in_query(query)

    chunks, sources = [], []

    if entities:
        # --- Entity-aware retrieval ---
        per_entity_k = max(3, top_k // len(entities))
        for entity_name, etype in entities:
            results = vector_store.query_by_entity(
                query_text=query,
                entity_name=entity_name,
                top_k=per_entity_k,
            )
            _collect(results, chunks, sources)

        # If we didn't get enough, pad with a general query
        if len(chunks) < top_k:
            remaining = top_k - len(chunks)
            results = vector_store.query(
                query_text=query,
                top_k=remaining,
                filter_type=query_type,
            )
            _collect(results, chunks, sources)
    else:
        # --- General semantic search ---
        results = vector_store.query(
            query_text=query,
            top_k=top_k,
            filter_type=query_type,
        )
        _collect(results, chunks, sources)

    return {
        "chunks": chunks,
        "query_type": query_type or "mixed",
        "sources": sources,
    }


def _collect(results: dict, chunks: list, sources: list):
    """Extract docs and metadata from a ChromaDB result."""
    if not results or not results["documents"] or not results["documents"][0]:
        return
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        if doc not in chunks:  # avoid duplicates
            chunks.append(doc)
            sources.append({
                "entity": meta["entity"],
                "type": meta["type"],
                "section": meta["section"],
                "relevance_score": round(1 - dist, 4),
            })
