from typing import Dict, Any
from agents.base import BaseAgent
from core.state import AgentState

class MemoryAgent(BaseAgent):
    """MemoryAgent persists task executions and queries episodic/semantic memory for context."""

    async def run(self, state: AgentState) -> Dict[str, Any]:
        # This agent can consolidate episodic memories or update working state.
        # In a basic structure, it just logs its execution.
        message = {"role": self.name, "content": "Memory agent synchronized task state."}
        
        return {
            "messages": state.get("messages", []) + [message]
        }
