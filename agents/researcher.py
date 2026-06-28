from typing import Dict, Any
from agents.base import BaseAgent
from core.state import AgentState

class ResearcherAgent(BaseAgent):
    """ResearcherAgent gathers facts, APIs, and background information to help the Coder."""

    async def run(self, state: AgentState) -> Dict[str, Any]:
        task = state.get("task", "")
        plan = state.get("plan", "")
        
        system_instruction = (
            "You are the Researcher Agent. Your goal is to identify core concepts, "
            "relevant libraries, API definitions, or technical constraints required to implement the plan."
        )
        
        prompt = (
            f"Original Task: {task}\n\n"
            f"Execution Plan:\n{plan}\n\n"
            f"Please conduct research and provide a summary of the required background, APIs, and libraries."
        )
        
        research = await self.llm_provider.generate(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=0.3
        )
        
        message = {"role": self.name, "content": "Completed technical research."}
        
        return {
            "research_results": research,
            "messages": state.get("messages", []) + [message]
        }
