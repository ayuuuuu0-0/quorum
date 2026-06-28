from typing import Dict, Any
from agents.base import BaseAgent
from core.state import AgentState

class CoderAgent(BaseAgent):
    """CoderAgent writes the actual code implementation based on plan and research."""

    async def run(self, state: AgentState) -> Dict[str, Any]:
        task = state.get("task", "")
        plan = state.get("plan", "")
        research = state.get("research_results", "")
        critic_feedback = state.get("critic_feedback", "")
        
        system_instruction = (
            "You are the Coder Agent. Your sole purpose is to produce high-quality, "
            "correct, and robust code. Respond ONLY with clean code or a code block, "
            "adding comments only where necessary."
        )
        
        prompt = (
            f"Original Task: {task}\n\n"
            f"Execution Plan:\n{plan}\n\n"
            f"Technical Research:\n{research}\n\n"
        )
        if critic_feedback:
            prompt += f"Previous Critic Feedback:\n{critic_feedback}\n\nPlease revise the code to address this feedback."
        else:
            prompt += "Please implement the solution code."
            
        code = await self.llm_provider.generate(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=0.2
        )
        
        message = {"role": self.name, "content": "Generated code implementation."}
        
        return {
            "code": code,
            "messages": state.get("messages", []) + [message]
        }
