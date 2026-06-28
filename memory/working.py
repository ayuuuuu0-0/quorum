import json
from typing import Dict, Any, Optional
import redis.asyncio as aioredis
from core.config import settings

class WorkingMemory:
    """WorkingMemory utilizes Redis to manage short-term state / active agent session states."""

    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url or settings.REDIS_URL
        self._client: Optional[aioredis.Redis] = None

    async def get_client(self) -> aioredis.Redis:
        if self._client is None:
            self._client = aioredis.from_url(self.redis_url, decode_responses=True)
        return self._client

    async def save_state(self, task_id: str, state: Dict[str, Any], expire_seconds: int = 3600) -> None:
        """Save task execution state to Redis with an expiration timeout."""
        client = await self.get_client()
        serialized = json.dumps(state)
        await client.set(f"quorum:state:{task_id}", serialized, ex=expire_seconds)

    async def load_state(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Load task execution state from Redis."""
        client = await self.get_client()
        data = await client.get(f"quorum:state:{task_id}")
        if data:
            return json.loads(data)
        return None

    async def clear_state(self, task_id: str) -> None:
        """Remove task state from Redis."""
        client = await self.get_client()
        await client.delete(f"quorum:state:{task_id}")

    async def close(self) -> None:
        if self._client is not None:
            await self._client.close()
            self._client = None
