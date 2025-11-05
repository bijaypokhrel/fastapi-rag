# FastAPI RAG Backend

This repository contains a complete backend solution for a Conversational RAG (Retrieval-Augmented Generation) task using FastAPI.

Features:
- Document ingestion endpoint supporting `.pdf` and `.txt`
- Two chunking strategies (sliding window and sentence grouping)
- Embeddings (OpenAI) and vector storage adapter for Qdrant
- Conversational RAG endpoint (custom retrieval + LLM prompting)
- Redis-based chat memory
- Booking endpoint that uses an LLM to extract booking info and stores it in SQL (SQLModel/SQLite by default)
- Clean, typed, modular code (no RetrievalQAChain, no FAISS/Chroma)

## Quickstart (local)
1. Create virtualenv and install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and set your keys:
```bash
cp .env.example .env
# Edit .env to set OPENAI_API_KEY, QDRANT_URL, REDIS_URL, etc.
```

3. Start Qdrant and Redis (Docker):
```bash
docker run -p 6333:6333 qdrant/qdrant
docker run -p 6379:6379 redis
```

4. Run the app:
```bash
uvicorn app.main:app --reload --port 8000
```

## Endpoints
- `POST /ingest/document` — Upload `.pdf` or `.txt`, choose `chunk_strategy` (`sliding` or `sentence`)
- `POST /rag/query` — Query RAG with `session_id` and `query`
- `POST /rag/book` — Create an interview booking using LLM parsing

## Notes
- This repo is designed for demonstration. For production: add authentication, background jobs, better error handling, token-aware chunking, and secure secrets.

