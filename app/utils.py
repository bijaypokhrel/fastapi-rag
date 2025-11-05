from typing import List
from PyPDF2 import PdfReader
import io
import nltk
nltk.download('punkt', quiet=True)
from nltk.tokenize import sent_tokenize

def read_pdf_bytes(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    texts = []
    for page in reader.pages:
        texts.append(page.extract_text() or "")
    return "\n".join(texts)

def read_txt_bytes(file_bytes: bytes) -> str:
    return file_bytes.decode('utf-8', errors='ignore')

def simple_sentence_chunks(text: str, max_chars: int=500) -> List[str]:
    sentences = sent_tokenize(text)
    chunks = []
    cur = []
    cur_len = 0
    for s in sentences:
        if cur_len + len(s) + 1 <= max_chars:
            cur.append(s)
            cur_len += len(s) + 1
        else:
            if cur:
                chunks.append(" ".join(cur))
            cur = [s]
            cur_len = len(s) + 1
    if cur:
        chunks.append(" ".join(cur))
    return chunks

def sliding_window_chunks(text: str, size: int=500, overlap: int=50) -> List[str]:
    if size <= 0:
        return []
    step = size - overlap
    if step <= 0:
        step = max(1, size // 2)
    chunks = []
    for i in range(0, len(text), step):
        chunks.append(text[i:i+size])
    return chunks
