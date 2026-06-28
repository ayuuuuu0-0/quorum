from abc import ABC, abstractmethod
from typing import Dict, Any
from core.state import AgentState
from llm.base import BaseLLMProvider

class BaseAgent(ABC):
    """Abstract base class that all specialized agents inherit from."""

    def __init__(self, name: str, llm_provider: BaseLLMProvider):
        """Initialize agent with name and LLM provider."""
        self.name = name
        self.llm_provider = llm_provider

    @abstractmethod
    async def run(self, state: AgentState) -> Dict[str, Any]:
        """Execute the agent's logic.

        Args:
            state: The current LangGraph AgentState.

        Returns:
            A dictionary containing the updates to the state.
        """
        pass
