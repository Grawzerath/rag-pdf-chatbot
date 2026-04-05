# RAG PDF Chatbot

AI-powered document Q&A using Claude API with retrieval-augmented generation.

## Features

- Load PDF, TXT, and Markdown documents
- Automatic chunking with overlap for context preservation
- Keyword search (default) or ChromaDB vector search (optional)
- Claude API generates answers from retrieved context
- FastAPI REST endpoint for integration

## Quick Start

```bash
# Install
pip install anthropic python-dotenv
cp .env.example .env  # Add your ANTHROPIC_API_KEY

# Load documents
python app.py load docs/guide.txt

# Ask questions
python app.py ask "How do I configure the API?"

# Check stats
python app.py stats
```

## Architecture

```
Document → DocProcessor → chunk_text() → RAGPipeline
                                              ↓
Question → keyword_search() / VectorStore → top-K chunks
                                              ↓
                                    Claude API → Answer
```

## API (FastAPI)

```bash
# Start server
uvicorn app:create_api --host 0.0.0.0 --port 8000

# Load document
curl -X POST http://localhost:8000/load -d '{"path": "docs/guide.txt"}'

# Ask question
curl -X POST http://localhost:8000/ask -d '{"question": "How to configure?"}'
```

## Tech Stack

- **Claude API** — Answer generation with tool_use support
- **ChromaDB** (optional) — Vector embeddings for semantic search
- **FastAPI** — REST API endpoint
- **Forge Framework** — RAGPipeline + DocProcessor components

## Built With

[Forge Framework](https://github.com/Grawzerath/forge-framework) — AI-augmented development orchestration
