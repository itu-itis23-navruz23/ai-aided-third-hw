"""
Quick smoke test for the RAG pipeline.

Usage:
    python tests/test_queries.py

Requires: ingestion already completed (python ingest.py).
"""

import sys
import os

# Allow imports from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.vectorstore import VectorStore
from rag.retriever import retrieve, classify_query
from rag.generator import generate_answer

# ── Test queries from homework spec ──────────────────────────────────
PEOPLE_QUERIES = [
    "Who was Albert Einstein and what is he known for",
    "What did Marie Curie discover",
    "Why is Nikola Tesla famous",
    "Compare Lionel Messi and Cristiano Ronaldo",
    "What is Frida Kahlo known for",
]

PLACE_QUERIES = [
    "Where is the Eiffel Tower located",
    "Why is the Great Wall of China important",
    "What is Machu Picchu",
    "What was the Colosseum used for",
    "Where is Mount Everest",
]

MIXED_QUERIES = [
    "Which famous place is located in Turkey",
    "Which person is associated with electricity",
    "Compare Albert Einstein and Nikola Tesla",
    "Compare the Eiffel Tower and the Statue of Liberty",
]

FAILURE_QUERIES = [
    "Who is the president of Mars",
    "Tell me about a random unknown person John Doe",
]


def test_classification():
    """Test query classification."""
    print("\n🔍 Testing query classification...")
    tests = [
        ("Who was Albert Einstein", "person"),
        ("Where is the Eiffel Tower", "place"),
        ("Compare Einstein and the Colosseum", None),  # mixed
        ("Tell me something", None),  # ambiguous
    ]
    passed = 0
    for query, expected in tests:
        result = classify_query(query)
        ok = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        print(f"  {ok} '{query}' → {result} (expected {expected})")
    print(f"  Classification: {passed}/{len(tests)} passed")
    return passed == len(tests)


def test_retrieval(vs):
    """Test that retrieval returns results."""
    print("\n📥 Testing retrieval...")
    passed = 0
    for q in PEOPLE_QUERIES[:2] + PLACE_QUERIES[:2]:
        result = retrieve(q, vs, top_k=3)
        has_chunks = len(result["chunks"]) > 0
        ok = "✅" if has_chunks else "❌"
        if has_chunks:
            passed += 1
        print(f"  {ok} '{q}' → {len(result['chunks'])} chunks ({result['query_type']})")
    total = 4
    print(f"  Retrieval: {passed}/{total} passed")
    return passed == total


def test_generation(vs):
    """Test end-to-end generation with a few queries."""
    print("\n💬 Testing generation (this may take a minute)...")

    # Normal query
    q = "Who was Albert Einstein and what is he known for"
    result = retrieve(q, vs, top_k=5)
    answer = generate_answer(q, result["chunks"], stream=False)
    has_answer = len(answer) > 20
    ok = "✅" if has_answer else "❌"
    print(f"  {ok} Normal query: got {len(answer)} chars")
    if has_answer:
        print(f"     Preview: {answer[:150]}...")

    # Failure case
    q2 = "Who is the president of Mars"
    result2 = retrieve(q2, vs, top_k=5)
    answer2 = generate_answer(q2, result2["chunks"], stream=False)
    is_idk = "don't" in answer2.lower() or "no" in answer2.lower()[:50]
    ok2 = "✅" if is_idk else "⚠️"
    print(f"  {ok2} Failure case: {'correctly refused' if is_idk else 'may have hallucinated'}")
    if not is_idk:
        print(f"     Preview: {answer2[:150]}...")

    return has_answer


def main():
    print("=" * 60)
    print("🧪 Wikipedia RAG — Smoke Tests")
    print("=" * 60)

    vs = VectorStore()
    stats = vs.get_stats()
    print(f"\n📊 Database: {stats['total_chunks']} chunks")

    if stats["total_chunks"] == 0:
        print("❌ Database is empty! Run 'python ingest.py' first.")
        sys.exit(1)

    all_ok = True
    all_ok &= test_classification()
    all_ok &= test_retrieval(vs)
    all_ok &= test_generation(vs)

    print("\n" + "=" * 60)
    if all_ok:
        print("✅ All smoke tests passed!")
    else:
        print("⚠️  Some tests had issues — check output above.")
    print("=" * 60)


if __name__ == "__main__":
    main()
