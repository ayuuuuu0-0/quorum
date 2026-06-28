import pytest
from core.state import AgentState
from graph.router import route_after_critic

def test_router_below_threshold():
    # Test confidence score below threshold (default is 0.7)
    state: AgentState = {
        "task": "Test task",
        "messages": [],
        "plan": None,
        "research_results": None,
        "code": "code",
        "critic_feedback": "Not enough comments",
        "confidence_score": 0.5,
        "pro_escalation": False,
        "final_output": None,
        "metadata": {}
    }
    
    destination = route_after_critic(state)
    assert destination == "coder"

def test_router_above_threshold():
    # Test confidence score above or equal to threshold
    state: AgentState = {
        "task": "Test task",
        "messages": [],
        "plan": None,
        "research_results": None,
        "code": "code",
        "critic_feedback": "Perfect",
        "confidence_score": 0.85,
        "pro_escalation": False,
        "final_output": None,
        "metadata": {}
    }
    
    destination = route_after_critic(state)
    assert destination == "synthesizer"
