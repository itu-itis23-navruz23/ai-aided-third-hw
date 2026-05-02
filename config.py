"""Central configuration for the Wikipedia RAG system."""

import os

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DB_DIR = os.path.join(os.path.expanduser("~"), ".wikipedia_rag", "chroma_db")

# --- Ollama ---
OLLAMA_BASE_URL = "http://localhost:11434"
LLM_MODEL = "llama3.2:3b"
EMBEDDING_MODEL = "nomic-embed-text"

# --- Chunking ---
CHUNK_SIZE = 1000   # characters
CHUNK_OVERLAP = 150  # characters

# --- Retrieval ---
TOP_K = 5
COLLECTION_NAME = "wikipedia_rag"

# --- Entities to Ingest ---
PEOPLE = [
    "Albert Einstein",
    "Marie Curie",
    "Leonardo da Vinci",
    "William Shakespeare",
    "Ada Lovelace",
    "Nikola Tesla",
    "Lionel Messi",
    "Cristiano Ronaldo",
    "Taylor Swift",
    "Frida Kahlo",
    "Mahatma Gandhi",
    "Nelson Mandela",
    "Cleopatra",
    "Isaac Newton",
    "Wolfgang Amadeus Mozart",
    "Pablo Picasso",
    "Napoleon Bonaparte",
    "Martin Luther King Jr.",
    "Charles Darwin",
    "Stephen Hawking",
]

PLACES = [
    "Eiffel Tower",
    "Great Wall of China",
    "Taj Mahal",
    "Grand Canyon",
    "Machu Picchu",
    "Colosseum",
    "Hagia Sophia",
    "Statue of Liberty",
    "Pyramids of Giza",
    "Mount Everest",
    "Stonehenge",
    "Petra",
    "Angkor Wat",
    "Great Barrier Reef",
    "Niagara Falls",
    "Santorini",
    "Amazon rainforest",
    "Galápagos Islands",
    "Acropolis of Athens",
    "Chichen Itza",
]

# --- Prompt Template ---
SYSTEM_PROMPT = """You are a helpful assistant that answers questions using ONLY the provided context from Wikipedia articles.

Rules:
1. Base your answer ONLY on the provided context.
2. If the answer is not in the context, say "I don't have enough information in my knowledge base to answer this question."
3. Do NOT make up or hallucinate information.
4. Be concise but informative.
5. If the question asks to compare entities, use information from the context about each entity.
6. When relevant, mention which entity (person or place) the information is about."""
