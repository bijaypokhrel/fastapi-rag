from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
from .utils import read_pdf_bytes, read_txt_bytes, sliding_window_chunks, simple_sentence_chunks
from .embeddings import embed_texts_sync
from .vector_store import VectorStore
from .db import get_session, engine
from .models import DocumentMetadata, IngestResponse
from datetime import datetime
import uuid

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/document", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...), chunk_strategy: str = Form("sliding"), chunk_size: int = Form(None), chunk_overlap: int = Form(None)):
    content = await file.read()
    if file.filename.endswith(".pdf"):
        text = read_pdf_bytes(content)
    elif file.filename.endswith(".txt"):
        text = read_txt_bytes(content)
    else:
        raise HTTPException(status_code=400, detail="Only .pdf and .txt allowed")

    cs = int(chunk_size) if chunk_size else 500
    co = int(chunk_overlap) if chunk_overlap else 50
    if chunk_strategy == "sliding":
        chunks = sliding_window_chunks(text, size=cs, overlap=co)
    elif chunk_strategy == "sentence":
        chunks = simple_sentence_chunks(text, max_chars=cs)
    else:
        raise HTTPException(status_code=400, detail="unknown chunk_strategy")

    # embeddings in batches
    batch_size = 32
    vectors = []
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i+batch_size]
        emb = embed_texts_sync(batch)
        vectors.extend(emb)

    # persist metadata
    from sqlmodel import Session
    doc = DocumentMetadata(doc_name=file.filename, uploaded_at=datetime.utcnow())
    with Session(engine) as session:
        session.add(doc)
        session.commit()
        session.refresh(doc)
        doc_id = doc.id

    # prepare upsert
    store = VectorStore(collection_name="documents")
    ids = []
    metas = []
    for idx, chunk in enumerate(chunks):
        vid = f"{doc_id}_{idx}_{uuid.uuid4().hex}"
        ids.append(vid)
        metas.append({"doc_id": doc_id, "chunk_index": idx, "text": chunk})

    store.upsert(vectors=vectors, metadatas=metas, ids=ids)
    return IngestResponse(doc_id=doc_id, inserted_vectors=len(vectors))
