import re
from typing import Dict, Any
from agents.base import BaseAgent
from core.state import AgentState

class CriticAgent(BaseAgent):
    """CriticAgent reviews code quality, security, correctness, and returns feedback with a score."""

    async def run(self, state: AgentState) -> Dict[str, Any]:
        task = state.get("task", "")
        code = state.get("code", "")
        
        system_instruction = (
            "You are the Critic Agent. Review the code against the original requirements.\n"
            "You must respond in the following format:\n"
            "SCORE: <a number between 0.0 and 1.0 indicating your confidence in the solution's correctness>\n"
            "FEEDBACK: <detailed comments detailing any bugs, edge cases, improvements, or approval>"
        )
        
        prompt = (
            f"Original Task: {task}\n\n"
            f"Implemented Code:\n{code}\n\n"
            f"Evaluate the code and output the SCORE and FEEDBACK."
        )
        
        evaluation = await self.llm_provider.generate(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=0.1
        )
        
        # Parse score and feedback
        score = 0.0
        feedback = "Failed to parse critic feedback."
        
        score_match = re.search(r"SCORE:\s*([0-9.]+)", evaluation, re.IGNORECASE)
        feedback_match = re.search(r"FEEDBACK:\s*(.*)", evaluation, re.IGNORECASE | re.DOTALL)
        
        if score_match:
            try:
                score = float(score_match.group(1))
            except ValueError:
                score = 0.5
        
        if feedback_match:
            feedback = feedback_match.group(1).strip()
            
        message = {"role": self.name, "content": f"Reviewed code. Confidence score: {score}"}
        
        return {
            "confidence_score": score,
            "critic_feedback": feedback,
            "messages": state.get("messages", []) + [message]
        }
