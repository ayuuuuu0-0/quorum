from typing import Dict, Any
from agents.base import BaseAgent
from core.state import AgentState

class PlannerAgent(BaseAgent):
    """PlannerAgent analyzes the input task and builds a structured implementation plan."""

    async def run(self, state: AgentState) -> Dict[str, Any]:
        task = state.get("task", "")
        system_instruction = (
            "You are the Planner Agent. Your job is to analyze the requested task "
            "and produce a step-by-step logical execution plan. Break it down clearly."
        )
        
        prompt = f"Create a execution plan for the following task:\n\n{task}"
        
        # Call the LLM provider
        plan = await self.llm_provider.generate(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=0.2
        )
        
        # Log transition
        message = {"role": self.name, "content": f"Created execution plan."}
        
        # Return state update
        return {
            "plan": plan,
            "messages": state.get("messages", []) + [message]
        }
