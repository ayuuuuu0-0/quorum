from typing import Dict, Any, List, Optional
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models
from core.config import settings

class SemanticMemory:
    """SemanticMemory interacts with Qdrant to store and query document/tool knowledge bases."""

    def __init__(self, url: Optional[str] = None):
        self.url = url or settings.QDRANT_URL
        self._client: Optional[AsyncQdrantClient] = None

    def get_client(self) -> AsyncQdrantClient:
        if self._client is None:
            self._client = AsyncQdrantClient(url=self.url)
        return self._client

    async def create_collection_if_not_exists(
        self,
        collection_name: str,
        vector_size: int = 768
    ) -> None:
        """Create a Qdrant collection if it does not already exist."""
        client = self.get_client()
        collections = await client.get_collections()
        existing = [c.name for c in collections.collections]
        
        if collection_name not in existing:
            await client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                )
            )

    async def upsert_document(
        self,
        collection_name: str,
        doc_id: str,
        text: str,
        embedding: List[float],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Upsert a document text and vector into Qdrant."""
        client = self.get_client()
        await self.create_collection_if_not_exists(collection_name, len(embedding))
        
        payload = metadata or {}
        payload["text"] = text
        
        # UUID or int ID is required by Qdrant
        await client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                    id=doc_id,
                    vector=embedding,
                    payload=payload
                )
            ]
        )

    async def search_documents(
        self,
        collection_name: str,
        query_embedding: List[float],
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for similar document segments in Qdrant."""
        client = self.get_client()
        collections = await client.get_collections()
        existing = [c.name for c in collections.collections]
        
        if collection_name not in existing:
            return []
            
        search_result = await client.search(
            collection_name=collection_name,
            query_vector=query_embedding,
            limit=limit
        )
        
        results = []
        for point in search_result:
            results.append({
                "id": point.id,
                "score": point.score,
                "payload": point.payload
            })
        return results

    async def close(self) -> None:
        if self._client is not None:
            # AsyncQdrantClient is closed automatically on GC, but let's cleanup if needed
            self._client = None
