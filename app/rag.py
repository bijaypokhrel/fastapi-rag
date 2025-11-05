from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from .chat_memory import append_message, get_messages
from .embeddings import embed_texts_sync
from .vector_store import VectorStore
from .config import settings
import openai
from .db import engine
from .models import Booking
from datetime import datetime
import uuid
import json, re

openai.api_key = settings.OPENAI_API_KEY

router = APIRouter(prefix="/rag", tags=["rag"])
store = VectorStore(collection_name="documents")

class QueryRequest(BaseModel):
    session_id: str
    query: str
    top_k: int = 5

class QueryResponse(BaseModel):
    answer: str
    source_chunks: list

@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    await append_message(req.session_id, "user", req.query)

    emb_resp = embed_texts_sync([req.query])
    qvec = emb_resp[0]

    results = store.query(qvec, top_k=req.top_k)
    contexts = []
    for r in results:
        payload = getattr(r, 'payload', None) or r
        text = payload.get('text') if isinstance(payload, dict) else (payload.payload.get('text') if hasattr(payload, 'payload') else '')
        contexts.append(text or '')

    mem = await get_messages(req.session_id)
    messages = []
    for m in mem:
        messages.append({"role": m["role"], "content": m["text"]})
    system = {"role": "system", "content": "You are an assistant answering user queries using provided context snippets. Use only context for facts; if you must speculate, be explicit."}
    context_block = "\n\n---\n\n".join(contexts)
    user_prompt = f"Context:\n{context_block}\n\nUser question: {req.query}\nAnswer concisely and cite chunk indices if helpful."
    messages = [system] + messages + [{"role":"user","content":user_prompt}]

    chat_resp = openai.ChatCompletion.create(model=settings.LLM_MODEL, messages=messages, max_tokens=400)
    answer = chat_resp["choices"][0]["message"]["content"]

    await append_message(req.session_id, "assistant", answer)
    return QueryResponse(answer=answer, source_chunks=contexts)

@router.post("/book")
async def book_via_llm(session_id: str = Query(...), text: str = Query(...)):
    prompt = f"Extract booking information from the following text. Return JSON with fields: name, email, date (YYYY-MM-DD), time (HH:MM). If field not present return empty string.\n\nText: \"{text}\"\""
    resp = openai.ChatCompletion.create(model=settings.LLM_MODEL, messages=[{"role":"user","content":prompt}], max_tokens=200)
    parsed = resp["choices"][0]["message"]["content"]

    try:
        obj = json.loads(parsed)
    except Exception:
        name = re.search(r"([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)", text)
        email = re.search(r"[\w\.-]+@[\w\.-]+", text)
        date = re.search(r"\d{4}-\d{2}-\d{2}", text)
        time = re.search(r"\d{2}:\d{2}", text)
        obj = {
            "name": name.group(0) if name else "",
            "email": email.group(0) if email else "",
            "date": date.group(0) if date else "",
            "time": time.group(0) if time else "",
        }

    if not obj.get("email"):
        raise HTTPException(status_code=400, detail="Could not extract email")
    from sqlmodel import Session
    booking = Booking(name=obj.get("name",""), email=obj["email"], date=obj.get("date",""), time=obj.get("time",""), created_at=datetime.utcnow())
    with Session(engine) as session:
        session.add(booking)
        session.commit()
        session.refresh(booking)
    await append_message(session_id, "system", f"Booking created: {booking.name} {booking.email} {booking.date} {booking.time}")
    return obj
