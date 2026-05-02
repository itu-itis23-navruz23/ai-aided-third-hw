"""ChromaDB vector store management."""

import os
import chromadb
from config import CHROMA_DB_DIR, COLLECTION_NAME
from rag.embedder import get_embedding, get_embeddings_batch


class VectorStore:
    """Manages the ChromaDB vector store for Wikipedia RAG."""

    def __init__(self):
        os.makedirs(CHROMA_DB_DIR, exist_ok=True)
        self.client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    # ------------------------------------------------------------------ #
    #  Write
    # ------------------------------------------------------------------ #
    def add_chunks(self, chunks: list) -> int:
        """
        Add (upsert) chunks into the collection.

        Args:
            chunks: List of dicts with 'text', 'entity', 'type', 'section'.

        Returns:
            Number of chunks stored.
        """
        if not chunks:
            return 0

        ids, documents, metadatas = [], [], []
        for i, c in enumerate(chunks):
            cid = f"{c['entity']}_{c['section']}_{i}".replace(" ", "_").lower()
            ids.append(cid)
            documents.append(c["text"])
            metadatas.append({
                "entity": c["entity"],
                "type": c["type"],
                "section": c["section"],
            })

        # Batch embed — much faster than one-by-one
        print(f"    Embedding {len(documents)} chunks...", end=" ", flush=True)
        embeddings = get_embeddings_batch(documents, prefix="search_document")
        print("done.")

        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )
        return len(chunks)

    # ------------------------------------------------------------------ #
    #  Read
    # ------------------------------------------------------------------ #
    def query(self, query_text: str, top_k: int = 5,
              filter_type: str = None) -> dict:
        """
        Query the vector store with optional type filter.
        """
        query_emb = get_embedding(query_text, prefix="search_query")

        where = {"type": filter_type} if filter_type else None

        return self.collection.query(
            query_embeddings=[query_emb],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

    def query_by_entity(self, query_text: str, entity_name: str,
                        top_k: int = 5) -> dict:
        """
        Query the vector store filtering by a specific entity name.
        Guarantees chunks from the target entity are returned.
        """
        query_emb = get_embedding(query_text, prefix="search_query")

        return self.collection.query(
            query_embeddings=[query_emb],
            n_results=top_k,
            where={"entity": entity_name},
            include=["documents", "metadatas", "distances"],
        )

    # ------------------------------------------------------------------ #
    #  Utils
    # ------------------------------------------------------------------ #
    def get_stats(self) -> dict:
        """Return basic stats about the store."""
        return {
            "total_chunks": self.collection.count(),
            "collection_name": COLLECTION_NAME,
        }

    def reset(self):
        """Delete and recreate the collection."""
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
