from typing import List
from .config import settings
import openai
openai.api_key = settings.OPENAI_API_KEY

def embed_texts_sync(texts: List[str]) -> List[List[float]]:
    resp = openai.Embedding.create(model=settings.EMBEDDING_MODEL, input=texts)
    return [d['embedding'] for d in resp['data']]
