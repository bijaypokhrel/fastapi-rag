from typing import List, Dict, Any
from .config import settings
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, PointStruct

class VectorStore:
    def __init__(self, collection_name: str = "documents"):
        if not settings.QDRANT_URL:
            raise ValueError("QDRANT_URL not set in env")
        self.client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
        self.collection_name = collection_name

    def upsert(self, vectors: List[List[float]], metadatas: List[Dict[str, Any]], ids: List[str]):
        points = []
        for vec, meta, id_ in zip(vectors, metadatas, ids):
            points.append(PointStruct(id=id_, vector=vec, payload=meta))
        try:
            self.client.get_collection(self.collection_name)
        except Exception:
            dim = len(vectors[0]) if vectors else 1536
            self.client.recreate_collection(self.collection_name, vector_size=dim, distance=Distance.COSINE)
        self.client.upsert(self.collection_name, points)

    def query(self, vector: List[float], top_k: int = 5):
        resp = self.client.search(collection_name=self.collection_name, query_vector=vector, limit=top_k)
        return resp
