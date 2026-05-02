"""
Streamlit Chat UI for Wikipedia RAG Assistant.

Run:  streamlit run app.py
"""

import streamlit as st
from rag.vectorstore import VectorStore
from rag.retriever import retrieve
from rag.generator import generate_answer

# ── Page Config ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Wikipedia RAG Assistant",
    page_icon="📚",
    layout="wide",
)

# ── Custom CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
/* ---------- background ---------- */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
}
/* ---------- header ---------- */
.main-title {
    text-align: center;
    padding: 0.6rem 0 0;
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.4rem;
    font-weight: 800;
}
.sub-title {
    text-align: center;
    color: #a0aec0;
    font-size: 1.05rem;
    margin-bottom: 1.5rem;
}
/* ---------- source cards ---------- */
.src-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 8px;
    padding: 0.7rem 0.9rem;
    margin-bottom: 0.45rem;
    font-size: 0.88rem;
}
/* ---------- stat box ---------- */
.stat-box {
    background: rgba(102,126,234,0.14);
    border: 1px solid rgba(102,126,234,0.28);
    border-radius: 10px;
    padding: 0.9rem;
    text-align: center;
    margin-bottom: 0.6rem;
}
</style>
""", unsafe_allow_html=True)

# ── Session State ────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = VectorStore()
if "last_sources" not in st.session_state:
    st.session_state.last_sources = []

vs: VectorStore = st.session_state.vector_store

# ── Sidebar ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    stats = vs.get_stats()
    st.markdown(
        f'<div class="stat-box">'
        f'<strong>📊 Database</strong><br>'
        f'{stats["total_chunks"]} chunks indexed</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")
    top_k = st.slider("🔍 Top-K chunks", 1, 15, 5)
    show_sources = st.checkbox("📄 Show sources", value=True)
    st.markdown("---")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages.clear()
        st.session_state.last_sources.clear()
        st.rerun()

    if st.button("⚠️ Reset Database"):
        vs.reset()
        st.session_state.messages.clear()
        st.session_state.last_sources.clear()
        st.success("Database reset!")
        st.rerun()

    # -- show last sources --
    if show_sources and st.session_state.last_sources:
        st.markdown("---")
        st.markdown("### 📑 Retrieved Sources")
        for src in st.session_state.last_sources:
            icon = "👤" if src["type"] == "person" else "🏛️"
            st.markdown(
                f'<div class="src-card">'
                f'<strong>{icon} {src["entity"]}</strong><br>'
                f'<small>Section: {src["section"]}</small><br>'
                f'<small>Relevance: {src["relevance_score"]:.1%}</small>'
                f'</div>',
                unsafe_allow_html=True,
            )

# ── Header ───────────────────────────────────────────────────────────
st.markdown('<h1 class="main-title">📚 Wikipedia RAG Assistant</h1>',
            unsafe_allow_html=True)
st.markdown(
    '<p class="sub-title">'
    'Ask me anything about famous people and places — '
    'powered by local LLM + Wikipedia</p>',
    unsafe_allow_html=True,
)

# ── Chat History ─────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Chat Input ───────────────────────────────────────────────────────
if prompt := st.chat_input("Ask a question about a famous person or place..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Check if DB has data
    if stats["total_chunks"] == 0:
        no_data = ("⚠️ The database is empty. Please run "
                   "`python ingest.py` first to ingest Wikipedia data.")
        st.session_state.messages.append({"role": "assistant", "content": no_data})
        with st.chat_message("assistant"):
            st.markdown(no_data)
    else:
        # Retrieve
        result = retrieve(prompt, vs, top_k=top_k)
        st.session_state.last_sources = result["sources"]

        # Generate (streaming)
        with st.chat_message("assistant"):
            placeholder = st.empty()
            full_response = ""
            for token in generate_answer(prompt, result["chunks"], stream=True):
                full_response += token
                placeholder.markdown(full_response + "▌")
            placeholder.markdown(full_response)

        st.session_state.messages.append(
            {"role": "assistant", "content": full_response}
        )

        # Refresh sidebar sources
        st.rerun()
