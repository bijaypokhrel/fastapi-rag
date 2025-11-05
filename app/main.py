from fastapi import FastAPI
from .ingest import router as ingest_router
from .rag import router as rag_router
from .db import init_db

app = FastAPI(title="FastAPI RAG Backend")

app.include_router(ingest_router)
app.include_router(rag_router)

@app.on_event("startup")
async def startup():
    init_db()
