import uuid
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List

from core.state import AgentState
from core.config import settings
from llm.gemini_provider import GeminiProvider
from graph.builder import create_agent_graph
from memory.working import WorkingMemory
from memory.episodic import EpisodicMemory
from streaming.kafka_producer import TrajectoryProducer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Quorum Multi-Agent Orchestration System API", version="1.0.0")

# Initialize clients/providers
flash_provider = GeminiProvider(model_name="gemini-2.0-flash")
pro_provider = GeminiProvider(model_name="gemini-2.5-pro")

working_mem = WorkingMemory()
episodic_mem = EpisodicMemory()
trajectory_producer = TrajectoryProducer()

# Compile graph
compiled_graph = create_agent_graph(flash_provider, pro_provider)

class TaskRequest(BaseModel):
    task: str
    metadata: Optional[Dict[str, Any]] = None

class TaskResponse(BaseModel):
    task_id: str
    status: str
    final_output: Optional[str] = None
    trajectory: List[Dict[str, Any]] = []

@app.get("/health")
def health_check():
    return {"status": "healthy", "config": {"confidence_threshold": settings.CONFIDENCE_THRESHOLD}}

@app.post("/tasks", response_model=TaskResponse)
async def run_task(request: TaskRequest):
    """Run a task through the Quorum multi-agent state graph."""
    task_id = str(uuid.uuid4())
    logger.info(f"Received task {task_id}: {request.task}")

    # 1. Initialize State
    initial_state: AgentState = {
        "task": request.task,
        "messages": [],
        "plan": None,
        "research_results": None,
        "code": None,
        "critic_feedback": None,
        "confidence_score": 0.0,
        "pro_escalation": False,
        "final_output": None,
        "metadata": request.metadata or {}
    }

    # Save initial state to working memory
    await working_mem.save_state(task_id, initial_state)

    try:
        # 2. Run graph execution
        # Use await compiled_graph.ainvoke to execute the graph asynchronously
        final_state = await compiled_graph.ainvoke(initial_state)

        # 3. Publish to Kafka stream
        trajectory_producer.publish_event(
            event_type="task_completed",
            data={
                "task_id": task_id,
                "task": request.task,
                "messages": final_state.get("messages", [])
            }
        )

        # 4. Save to Episodic memory (Postgres + pgvector)
        # Mock embedding since we don't have active embedding logic yet
        mock_embedding = [0.0] * 768
        try:
            await episodic_mem.save_episode(
                task_id=task_id,
                task_description=request.task,
                trajectory=final_state.get("messages", []),
                embedding=mock_embedding,
                metadata=request.metadata
            )
        except Exception as e:
            logger.warning(f"Could not write episodic memory to Postgres: {e}")

        # 5. Update/Clean Working memory
        await working_mem.save_state(task_id, final_state)

        return TaskResponse(
            task_id=task_id,
            status="completed",
            final_output=final_state.get("final_output"),
            trajectory=final_state.get("messages", [])
        )

    except Exception as e:
        logger.error(f"Error running task {task_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.on_event("shutdown")
async def shutdown_event():
    await working_mem.close()
    await episodic_mem.close()
    trajectory_producer.close()
