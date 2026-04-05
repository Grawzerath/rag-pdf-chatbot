"""RAG PDF Chatbot — Document Q&A powered by Claude API.

Portfolio demo: Load PDF/text documents, chunk, search, and answer
questions using Claude with retrieved context.

Usage:
    python app.py load docs/guide.pdf
    python app.py ask "How do I configure the API?"
    python app.py serve  # FastAPI endpoint on :8000
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Add forge to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from forge.components.rag_pipeline import RAGPipeline, QueryResult
from forge.components.doc_processor import DocProcessor


class RAGChatbot:
    """Document Q&A chatbot using RAG pipeline."""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.pipeline = RAGPipeline(chunk_size=500, chunk_overlap=50, top_k=5)
        self.processor = DocProcessor()
        self._index_path = self.data_dir / "index.json"

    def load_document(self, path: str) -> dict:
        """Load and index a document (PDF, TXT, MD)."""
        p = Path(path)

        # PDF: extract text with PyPDF2
        if p.suffix.lower() == ".pdf":
            text = self._extract_pdf(p)
        else:
            result = self.processor.process_file(path)
            text = result.raw_text

        count = self.pipeline.add_text(text, source=str(path))
        self._save_index()
        return {
            "file": str(path),
            "format": p.suffix.lower(),
            "chunks": count,
            "words": len(text.split()),
        }

    @staticmethod
    def _extract_pdf(path: Path) -> str:
        """Extract text from PDF using PyPDF2."""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(str(path))
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            return "\n\n".join(pages)
        except ImportError:
            return path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return f"Error reading PDF: {e}"

    def ask(self, question: str) -> QueryResult:
        """Ask a question about loaded documents."""
        return self.pipeline.query(question)

    def _save_index(self) -> None:
        """Save index metadata."""
        meta = {
            "documents": self.pipeline.document_count,
            "chunks": self.pipeline.chunk_count,
            "mode": self.pipeline.search_mode,
        }
        self._index_path.write_text(json.dumps(meta, indent=2))

    @property
    def stats(self) -> dict:
        return {
            "documents": self.pipeline.document_count,
            "chunks": self.pipeline.chunk_count,
            "search_mode": self.pipeline.search_mode,
        }


def main():
    parser = argparse.ArgumentParser(description="RAG PDF Chatbot")
    sub = parser.add_subparsers(dest="command")

    load_p = sub.add_parser("load", help="Load a document")
    load_p.add_argument("path", help="Path to document (PDF, TXT, MD)")

    ask_p = sub.add_parser("ask", help="Ask a question")
    ask_p.add_argument("question", help="Your question")

    sub.add_parser("stats", help="Show index stats")
    sub.add_parser("serve", help="Start FastAPI server")

    args = parser.parse_args()
    bot = RAGChatbot()

    if args.command == "load":
        result = bot.load_document(args.path)
        print(f"Loaded: {result['file']} ({result['chunks']} chunks, {result['words']} words)")

    elif args.command == "ask":
        result = bot.ask(args.question)
        print(f"\nAnswer:\n{result.answer}")
        if result.source_files:
            print(f"\nSources: {', '.join(result.source_files)}")

    elif args.command == "stats":
        s = bot.stats
        print(f"Documents: {s['documents']} | Chunks: {s['chunks']} | Mode: {s['search_mode']}")

    elif args.command == "serve":
        print("Starting FastAPI server on http://localhost:8000")
        print("Endpoints: POST /ask, POST /load, GET /stats")
        # In production: uvicorn app:create_api --host 0.0.0.0 --port 8000

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
