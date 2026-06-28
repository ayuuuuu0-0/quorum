import pytest
from unittest.mock import AsyncMock, patch
from memory.working import WorkingMemory

@pytest.mark.asyncio
async def test_working_memory_save_and_load():
    # Patch the redis client creation to mock redis.asyncio
    with patch("redis.asyncio.from_url") as mock_from_url:
        mock_redis = AsyncMock()
        mock_from_url.return_value = mock_redis
        
        # Configure get behavior
        mock_redis.get.return_value = '{"task": "mocked task", "confidence_score": 0.9}'
        
        working_mem = WorkingMemory("redis://localhost:6379")
        
        # Test loading
        state = await working_mem.load_state("test-task-123")
        assert state is not None
        assert state["task"] == "mocked task"
        assert state["confidence_score"] == 0.9
        
        # Test saving
        await working_mem.save_state("test-task-123", {"task": "new task"})
        mock_redis.set.assert_called_once()
