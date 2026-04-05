"""RAG Chatbot — Streamlit Web UI.

Run: streamlit run examples/rag_chatbot/ui.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
from app import RAGChatbot

st.set_page_config(page_title="RAG PDF Chatbot", page_icon="📚", layout="wide")

# Initialize
if "bot" not in st.session_state:
    st.session_state.bot = RAGChatbot()
if "messages" not in st.session_state:
    st.session_state.messages = []

bot = st.session_state.bot

# Sidebar — Document Upload
with st.sidebar:
    st.header("📄 Documents")
    uploaded = st.file_uploader("Upload document", type=["txt", "md", "pdf"])
    if uploaded:
        # Save temp and load
        tmp = Path(f"/tmp/{uploaded.name}")
        tmp.write_bytes(uploaded.getvalue())
        result = bot.load_document(str(tmp))
        st.success(f"Loaded: {result['chunks']} chunks, {result['words']} words")

    st.divider()
    stats = bot.stats
    st.metric("Documents", stats["documents"])
    st.metric("Chunks", stats["chunks"])
    st.metric("Search Mode", stats["search_mode"])

# Main — Chat
st.title("📚 RAG PDF Chatbot")
st.caption("Upload documents, then ask questions about them.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Sources"):
                st.text(msg["sources"])

if prompt := st.chat_input("Ask about your documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            result = bot.ask(prompt)
        st.markdown(result.answer)
        sources = ", ".join(result.source_files) if result.source_files else "No sources"
        with st.expander(f"Sources ({len(result.chunks)} chunks)"):
            for chunk in result.chunks:
                st.text(f"[{chunk.source}:{chunk.index}] {chunk.text[:200]}...")

    st.session_state.messages.append({
        "role": "assistant", "content": result.answer,
        "sources": sources,
    })
