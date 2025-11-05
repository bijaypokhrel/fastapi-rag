from sqlmodel import SQLModel, Field
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class DocumentMetadata(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    doc_name: str
    uploaded_at: datetime
    source: Optional[str] = None
    extra: Optional[str] = None

class VectorMetadata(BaseModel):
    id: str
    doc_id: int
    chunk_index: int
    text: str
    metadata: dict

class Booking(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: EmailStr
    date: str
    time: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

# API payloads
class IngestResponse(BaseModel):
    doc_id: int
    inserted_vectors: int

class BookingRequest(BaseModel):
    name: str
    email: EmailStr
    date: str
    time: str
