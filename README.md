# Wikipedia RAG Assistant

A fully local ChatGPT-style question-answering system powered by Wikipedia data, a local LLM (Ollama), and retrieval-augmented generation (RAG).

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Ollama](https://img.shields.io/badge/LLM-Ollama-green)
![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-orange)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)

## Overview

This system ingests Wikipedia articles about famous people and places, chunks and embeds them into a local vector database, and uses a local language model to answer questions grounded in retrieved context. **No external API calls are made** — everything runs on localhost.

### Architecture

```
Wikipedia API  →  Ingest  →  Chunk  →  Embed (nomic-embed-text)  →  ChromaDB
                                                                        ↓
User Query  →  Classify  →  Retrieve (top-k)  →  Prompt Build  →  LLM (llama3.2:3b)  →  Answer
```

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.10+ |
| Ollama | Latest ([install](https://ollama.com)) |

### Install Ollama Models

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Verify:
```bash
ollama list
# Should show llama3.2:3b and nomic-embed-text
```

## Installation

1. **Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/wikipedia-rag-assistant.git
cd wikipedia-rag-assistant
```

2. **Create a virtual environment (optional but recommended):**
```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the System

### Step 1: Start Ollama

Make sure Ollama is running in the background:
```bash
ollama serve
```

### Step 2: Ingest Wikipedia Data

```bash
python ingest.py
```

This will:
- Fetch 20 famous people and 20 famous places from Wikipedia
- Split articles into overlapping chunks (500 chars, 100 overlap)
- Generate embeddings using `nomic-embed-text`
- Store everything in ChromaDB (`data/chroma_db/`)

To reset and re-ingest:
```bash
python ingest.py --reset
```

### Step 3: Start the Application

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Usage

1. Type a question in the chat input
2. The system classifies the query (person/place/mixed)
3. Relevant chunks are retrieved from ChromaDB
4. The LLM generates a grounded answer
5. Sources are shown in the sidebar

### Example Queries

**People:**
- Who was Albert Einstein and what is he known for?
- What did Marie Curie discover?
- Why is Nikola Tesla famous?
- Compare Lionel Messi and Cristiano Ronaldo

**Places:**
- Where is the Eiffel Tower located?
- Why is the Great Wall of China important?
- What was the Colosseum used for?

**Mixed:**
- Which famous place is located in Turkey?
- Compare Albert Einstein and Nikola Tesla

**Failure Cases (expected "I don't know"):**
- Who is the president of Mars?
- Tell me about John Doe

## Project Structure

```
├── app.py                # Streamlit chat UI
├── ingest.py             # Wikipedia data ingestion
├── config.py             # Central configuration
├── requirements.txt      # Python dependencies
├── rag/
│   ├── __init__.py
│   ├── chunker.py        # Text chunking (overlap + section-aware)
│   ├── embedder.py       # Ollama embedding wrapper
│   ├── vectorstore.py    # ChromaDB management
│   ├── retriever.py      # Query classification + retrieval
│   └── generator.py      # LLM response generation
├── data/
│   └── chroma_db/        # Persistent vector store (auto-created)
├── product_prd.md        # Product Requirements Document
├── recommendation.md     # Production deployment recommendations
└── README.md             # This file
```

## Technical Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| LLM | llama3.2:3b | Good balance of quality and speed for 6GB VRAM |
| Embeddings | nomic-embed-text | High-quality 768-dim embeddings, runs locally via Ollama |
| Vector Store | ChromaDB (single collection + metadata) | Simpler than two stores; metadata filtering supports mixed queries |
| Chunking | 500-char with 100-char overlap | Fits embedding context; overlap prevents information loss at boundaries |
| Query Classification | Rule-based (entity names + keywords) | Simple, fast, and sufficient for the entity set |
| UI | Streamlit | Native chat components, rapid development |

## Limitations

- **Context window**: Limited by chunk size and top-k; very long answers may miss details
- **Query classification**: Simple keyword matching; may misclassify ambiguous queries
- **No conversation memory**: Each question is independent (no multi-turn context)
- **Single language**: English Wikipedia only
- **Ingestion speed**: Sequential embedding calls; could be parallelized

## Demo Video

https://youtu.be/-pGN5nPyTK8
