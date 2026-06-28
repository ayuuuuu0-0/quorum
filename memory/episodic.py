import json
import uuid
from typing import Dict, Any, List, Optional
import asyncpg
from core.config import settings

class EpisodicMemory:
    """EpisodicMemory utilizes PostgreSQL + pgvector to save and retrieve past trajectories."""

    def __init__(self, dsn: Optional[str] = None):
        self.dsn = dsn or settings.POSTGRES_URL
        self._pool: Optional[asyncpg.Pool] = None

    async def get_pool(self) -> asyncpg.Pool:
        if self._pool is None:
            self._pool = await asyncpg.create_pool(dsn=self.dsn)
        return self._pool

    async def save_episode(
        self,
        task_id: str,
        task_description: str,
        trajectory: List[Dict[str, Any]],
        embedding: List[float],
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Save a task execution trajectory and its embedding to Postgres."""
        pool = await self.get_pool()
        episode_id = str(uuid.uuid4())
        
        async with pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO episodic_memories (id, task_id, task_description, trajectory, metadata, embedding)
                VALUES ($1, $2, $3, $4, $5, $6)
                """,
                episode_id,
                task_id,
                task_description,
                json.dumps(trajectory),
                json.dumps(metadata or {}),
                embedding
            )
        return episode_id

    async def search_episodes(
        self,
        query_embedding: List[float],
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Find past episodes similar to the query embedding."""
        pool = await self.get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, task_id, task_description, trajectory, metadata, 
                       (embedding <=> $1) as distance
                FROM episodic_memories
                ORDER BY distance ASC
                LIMIT $2
                """,
                query_embedding,
                limit
            )
            
            results = []
            for row in rows:
                results.append({
                    "id": str(row["id"]),
                    "task_id": row["task_id"],
                    "task_description": row["task_description"],
                    "trajectory": json.loads(row["trajectory"]),
                    "metadata": json.loads(row["metadata"]),
                    "distance": row["distance"]
                })
            return results

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None
