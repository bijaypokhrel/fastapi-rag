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





# 1. Ensure you have Python 3.10/3.11 available
python3 --version

# 2. Create a virtual environment (use python3 to be safe)
python3 -m venv .venv

# 3. Activate it
source .venv/bin/activate

# 4. Upgrade pip & install requirements
pip install --upgrade pip
pip install -r requirements.txt




# add .env to .gitignore if not already
echo ".env" >> .gitignore
git add .gitignore
git commit -m "Ignore .env"


cp .env.example .env
# open it in VS Code and fill values
code .env



# Start Qdrant (vector DB)
docker run -d --name qdrant -p 6333:6333 qdrant/qdrant

# Start Redis
docker run -d --name redis -p 6379:6379 redis

docker ps
# you should see containers qdrant and redis




# from project root
uvicorn app.main:app --reload --port 8000



# Example: upload a text file using chunk_strategy=sentence
curl -X POST "http://localhost:8000/ingest/document" \
  -F "file=@/full/path/to/sample.txt" \
  -F "chunk_strategy=sentence"


curl -X POST "http://localhost:8000/ingest/document" \
  -F "file=@/Users/bijaypokhrel/Development/fastapi-rag/sample.txt" \
  -F "chunk_strategy=sentence"



curl -X POST "http://localhost:8000/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"test-session-1","query":"Summarize the document", "top_k":3}'



curl -G "http://localhost:8000/rag/book" \
  --data-urlencode "session_id=test-session-1" \
  --data-urlencode "text=Please book an interview for Bijay Pokhrel bijay@example.com on 2025-11-15 at 10:00"



```

2. Copy `.env.example` to `.env` and set your keys:
```bash
cp .env.example .env
# Edit .env to set OPENAI_API_KEY, QDRANT_URL, REDIS_URL, etc.
```

3. Start Qdrant and Redis (Docker):
```bash
docker run -p 6333:6333 qdrant/qdrant
docker run -d --name qdrant -p 6333:6333 qdrant/qdrant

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

