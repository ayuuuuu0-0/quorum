from typing import Literal
from core.state import AgentState
from core.config import settings

def route_after_critic(state: AgentState) -> Literal["synthesizer", "coder"]:
    """Decide where to route the agent based on confidence score."""
    score = state.get("confidence_score", 0.0)
    
    # Check if confidence threshold is met
    if score >= settings.CONFIDENCE_THRESHOLD:
        return "synthesizer"
        
    # If confidence is below threshold, route back to coder for a retry.
    # Note: State changes (like escalating to Pro or updating prompts) 
    # can be handled by the nodes themselves or within the router helper.
    return "coder"
