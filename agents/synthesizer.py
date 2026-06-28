from typing import Dict, Any
from agents.base import BaseAgent
from core.state import AgentState

class SynthesizerAgent(BaseAgent):
    """SynthesizerAgent aggregates the final results and compiles the user response."""

    async def run(self, state: AgentState) -> Dict[str, Any]:
        task = state.get("task", "")
        code = state.get("code", "")
        research = state.get("research_results", "")
        
        system_instruction = (
            "You are the Synthesizer Agent. Compile the final output for the user.\n"
            "Include the research results, design, and code in a professional markdown summary."
        )
        
        prompt = (
            f"Original Task: {task}\n\n"
            f"Research Results:\n{research}\n\n"
            f"Final Code:\n{code}\n\n"
            f"Synthesize the final presentation output."
        )
        
        final_output = await self.llm_provider.generate(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=0.3
        )
        
        message = {"role": self.name, "content": "Synthesized final output."}
        
        return {
            "final_output": final_output,
            "messages": state.get("messages", []) + [message]
        }
