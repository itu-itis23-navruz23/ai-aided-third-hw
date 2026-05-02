"""Wikipedia data ingestion script.

Usage:
    python ingest.py          # Ingest all entities
    python ingest.py --reset  # Reset DB then ingest
"""

import sys
import wikipediaapi
from config import PEOPLE, PLACES
from rag.chunker import chunk_wikipedia_page
from rag.vectorstore import VectorStore


def _extract_sections(page) -> list:
    """Recursively extract sections from a Wikipedia page."""
    SKIP = {
        "references", "external links", "see also",
        "further reading", "notes", "bibliography",
    }
    sections_data = []

    if page.summary:
        sections_data.append({"title": "Introduction", "text": page.summary})

    def _walk(sections):
        for s in sections:
            if s.text.strip() and s.title.lower() not in SKIP:
                sections_data.append({"title": s.title, "text": s.text})
            _walk(s.sections)

    _walk(page.sections)
    return sections_data


def ingest_entity(wiki, name: str, etype: str, vs: VectorStore) -> int:
    """Fetch a single Wikipedia page, chunk it, and store."""
    print(f"  📥 Fetching: {name}...", end=" ", flush=True)

    page = wiki.page(name)
    if not page.exists():
        print("❌ Page not found!")
        return 0

    sections = _extract_sections(page)
    chunks = chunk_wikipedia_page(sections, name, etype)
    print(f"({len(chunks)} chunks to embed)")
    count = vs.add_chunks(chunks)
    print(f"  ✅ {name}: {count} chunks stored")
    return count


def run_ingestion(reset: bool = False):
    """Run the full ingestion pipeline."""
    print("=" * 60)
    print("🚀 Wikipedia RAG — Data Ingestion")
    print("=" * 60)

    wiki = wikipediaapi.Wikipedia(
        user_agent="WikipediaRAG/1.0 (Educational Project)",
        language="en",
    )
    vs = VectorStore()

    if reset:
        print("⚠️  Resetting vector store...")
        vs.reset()

    total = 0

    print(f"\n👤 Ingesting {len(PEOPLE)} people...")
    print("-" * 40)
    for person in PEOPLE:
        total += ingest_entity(wiki, person, "person", vs)

    print(f"\n🏛️  Ingesting {len(PLACES)} places...")
    print("-" * 40)
    for place in PLACES:
        total += ingest_entity(wiki, place, "place", vs)

    stats = vs.get_stats()
    print("\n" + "=" * 60)
    print(f"✅ Ingestion complete!")
    print(f"   Total new chunks : {total}")
    print(f"   Stored chunks    : {stats['total_chunks']}")
    print("=" * 60)


if __name__ == "__main__":
    do_reset = "--reset" in sys.argv
    run_ingestion(reset=do_reset)
