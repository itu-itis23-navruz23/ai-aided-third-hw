"""Text chunking module for splitting Wikipedia articles into smaller pieces."""

from config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text(text: str, entity_name: str, entity_type: str,
               section: str = "Introduction") -> list:
    """
    Split text into overlapping chunks with metadata.

    Uses a sliding window with sentence-boundary alignment.
    The rfind search starts at (start + CHUNK_OVERLAP) to guarantee
    that 'start' always moves forward — preventing infinite loops.
    """
    if not text or not text.strip():
        return []

    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = min(start + CHUNK_SIZE, length)

        # Try to snap to a sentence boundary (only when not at EOF)
        if end < length:
            # Search for delimiters only AFTER the overlap zone
            # so that `end` is always > start + CHUNK_OVERLAP
            search_start = start + CHUNK_OVERLAP
            best = -1
            for delim in [". ", ".\n", "? ", "!\n", "\n\n"]:
                pos = text.rfind(delim, search_start, end)
                if pos > best:
                    best = pos + len(delim)
            if best > search_start:
                end = best

        piece = text[start:end].strip()
        if piece:
            chunks.append({
                "text": f"{entity_name} — {section}: {piece}",
                "entity": entity_name,
                "type": entity_type,
                "section": section,
            })

        # Advance — overlap guarantees context continuity
        if end >= length:
            break
        start = end - CHUNK_OVERLAP

    return chunks


def chunk_wikipedia_page(sections_data: list, entity_name: str,
                         entity_type: str) -> list:
    """Chunk an entire Wikipedia page organised by sections."""
    all_chunks = []
    for sec in sections_data:
        title = sec.get("title", "Introduction")
        text = sec.get("text", "")
        if text.strip():
            all_chunks.extend(chunk_text(text, entity_name, entity_type, title))
    return all_chunks
