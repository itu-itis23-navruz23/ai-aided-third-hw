# Product Requirements Document (PRD)

## Wikipedia RAG Assistant

### 1. Product Overview

**Product Name:** Wikipedia RAG Assistant  
**Version:** 1.0  
**Date:** May 2026  

A locally-running, ChatGPT-style question-answering system that retrieves information from Wikipedia articles about famous people and places and generates grounded answers using a local language model.

### 2. Problem Statement

Users need quick, accurate answers about well-known people and places without relying on cloud-based AI services. Current solutions either require internet-connected API calls (OpenAI, Google) or lack the contextual grounding that prevents hallucination. This system addresses both issues by running entirely on localhost with retrieval-augmented generation.

### 3. Target Users

- Students researching famous people and places
- Developers learning RAG system architecture
- Users in environments with limited internet access who need AI-powered Q&A

### 4. Functional Requirements

#### 4.1 Data Ingestion (FR-01)
- The system SHALL ingest Wikipedia articles for at least 20 famous people and 20 famous places
- The system SHALL support re-ingestion without creating duplicates
- The system SHALL handle missing Wikipedia pages gracefully

#### 4.2 Text Chunking (FR-02)
- The system SHALL split documents into overlapping chunks of configurable size
- The system SHALL preserve section context within each chunk
- The system SHALL prefix chunks with entity name and section for context

#### 4.3 Embedding & Storage (FR-03)
- The system SHALL generate embeddings using a local model (nomic-embed-text via Ollama)
- The system SHALL store embeddings in ChromaDB with metadata (entity name, type, section)
- The system SHALL use a single collection with metadata filtering (Option B)

#### 4.4 Retrieval (FR-04)
- The system SHALL classify queries as person, place, or mixed
- The system SHALL retrieve top-k relevant chunks based on cosine similarity
- The system SHALL apply metadata filters based on query classification

#### 4.5 Answer Generation (FR-05)
- The system SHALL generate answers using only retrieved context
- The system SHALL respond with "I don't know" when context is insufficient
- The system SHALL support streaming token-by-token output

#### 4.6 User Interface (FR-06)
- The system SHALL provide a chat-style web UI via Streamlit
- The system SHALL display chat history within a session
- The system SHALL show retrieved source chunks in a sidebar
- The system SHALL allow clearing chat history and resetting the database

### 5. Non-Functional Requirements

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-01 | Fully local execution | No external API calls |
| NFR-02 | Response latency | < 30 seconds for typical queries |
| NFR-03 | Storage | < 500 MB total (models excluded) |
| NFR-04 | Platform | Windows, macOS, Linux |
| NFR-05 | Dependencies | Minimal; pip-installable |

### 6. Technology Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| LLM | Ollama — llama3.2:3b |
| Embeddings | Ollama — nomic-embed-text |
| Vector Store | ChromaDB (persistent, SQLite-backed) |
| UI | Streamlit |
| Data Source | Wikipedia REST API (via wikipedia-api) |

### 7. Architecture

```
┌─────────────┐     ┌──────────┐     ┌──────────────┐     ┌──────────┐
│  Wikipedia   │────▶│  Chunker │────▶│  Embedder    │────▶│ ChromaDB │
│  (ingest.py) │     │          │     │  (Ollama)    │     │          │
└─────────────┘     └──────────┘     └──────────────┘     └────┬─────┘
                                                                │
┌─────────────┐     ┌──────────┐     ┌──────────────┐          │
│  Streamlit  │◀────│ Generator│◀────│  Retriever   │◀─────────┘
│  Chat UI    │     │  (Ollama)│     │  (classify + │
└─────────────┘     └──────────┘     │   query)     │
                                     └──────────────┘
```

### 8. Data Model

**ChromaDB Collection: `wikipedia_rag`**

| Field | Type | Description |
|-------|------|-------------|
| id | string | Unique chunk identifier |
| document | string | Chunk text (prefixed with entity + section) |
| embedding | float[] | 768-dim nomic-embed-text vector |
| metadata.entity | string | Entity name (e.g., "Albert Einstein") |
| metadata.type | string | "person" or "place" |
| metadata.section | string | Wikipedia section title |

### 9. User Flows

#### Flow 1: Data Ingestion
1. User runs `python ingest.py`
2. System fetches 40 Wikipedia pages
3. Pages are chunked and embedded
4. Chunks are stored in ChromaDB
5. Summary statistics are displayed

#### Flow 2: Question Answering
1. User opens Streamlit app
2. User types a question
3. System classifies query type
4. System retrieves top-k chunks
5. System generates grounded answer via LLM
6. Answer streams in chat UI; sources shown in sidebar

### 10. Success Metrics

- Correct answers for all example queries in the homework specification
- "I don't know" responses for out-of-scope queries
- System runs end-to-end on localhost without errors
- Ingestion completes in < 10 minutes
- Response time < 30 seconds per query

### 11. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| LLM hallucination | High | Strong system prompt; context-only instruction |
| Wikipedia API rate limits | Medium | One-time ingestion; cached in ChromaDB |
| Slow embedding on CPU | Medium | nomic-embed-text is small (274MB); batch processing |
| Ambiguous queries | Low | Rule-based classifier with fallback to mixed search |

### 12. Future Enhancements

- Multi-turn conversation memory
- Citation highlighting in answers
- Response caching for repeated queries
- Support for additional languages
- Model comparison dashboard (llama3.2 vs phi vs mistral)
