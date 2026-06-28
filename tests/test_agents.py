import pytest
from typing import Any, Dict, List, Optional
from llm.base import BaseLLMProvider
from core.state import AgentState
from agents.planner import PlannerAgent
from agents.researcher import ResearcherAgent
from agents.coder import CoderAgent
from agents.critic import CriticAgent
from agents.synthesizer import SynthesizerAgent

class MockLLMProvider(BaseLLMProvider):
    def __init__(self, response_text: str = "Mock response"):
        self.response_text = response_text
        self.last_prompt = None

    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: Optional[int] = None,
        **kwargs: Any
    ) -> str:
        self.last_prompt = prompt
        return self.response_text

    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        return self.response_text

@pytest.mark.asyncio
async def test_planner_agent():
    mock_llm = MockLLMProvider("Step 1: Test\nStep 2: Done")
    agent = PlannerAgent("TestPlanner", mock_llm)
    
    state: AgentState = {
        "task": "Test task",
        "messages": [],
        "plan": None,
        "research_results": None,
        "code": None,
        "critic_feedback": None,
        "confidence_score": 0.0,
        "pro_escalation": False,
        "final_output": None,
        "metadata": {}
    }
    
    result = await agent.run(state)
    assert "plan" in result
    assert "Step 1: Test" in result["plan"]
    assert len(result["messages"]) == 1
    assert result["messages"][0]["role"] == "TestPlanner"

@pytest.mark.asyncio
async def test_critic_agent():
    # Mocking a critic response structure
    mock_llm = MockLLMProvider("SCORE: 0.85\nFEEDBACK: The code looks solid and handles edge cases.")
    agent = CriticAgent("TestCritic", mock_llm)
    
    state: AgentState = {
        "task": "Test task",
        "messages": [],
        "plan": None,
        "research_results": None,
        "code": "print('hello')",
        "critic_feedback": None,
        "confidence_score": 0.0,
        "pro_escalation": False,
        "final_output": None,
        "metadata": {}
    }
    
    result = await agent.run(state)
    assert result["confidence_score"] == 0.85
    assert "solid and handles edge cases" in result["critic_feedback"]
