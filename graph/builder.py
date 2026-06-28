from typing import Dict, Any
from langgraph.graph import StateGraph, START, END
from core.state import AgentState
from core.config import settings
from llm.base import BaseLLMProvider
from graph.router import route_after_critic
from agents.planner import PlannerAgent
from agents.researcher import ResearcherAgent
from agents.coder import CoderAgent
from agents.critic import CriticAgent
from agents.synthesizer import SynthesizerAgent

def create_agent_graph(flash_provider: BaseLLMProvider, pro_provider: BaseLLMProvider):
    """Builds and compiles the multi-agent StateGraph using LangGraph."""
    
    # Initialize agents with their respective providers
    planner = PlannerAgent("Planner", flash_provider)
    researcher = ResearcherAgent("Researcher", flash_provider)
    synthesizer = SynthesizerAgent("Synthesizer", flash_provider)

    # Node wrappers to handle dynamic provider switching / state logic
    async def run_planner(state: AgentState) -> Dict[str, Any]:
        return await planner.run(state)

    async def run_researcher(state: AgentState) -> Dict[str, Any]:
        return await researcher.run(state)

    async def run_coder(state: AgentState) -> Dict[str, Any]:
        # If confidence was low and we need to retry, check if we should escalate to Pro
        escalate = False
        messages = state.get("messages", [])
        
        # Check if we have critic feedback already (which indicates it's a retry)
        if state.get("critic_feedback") and not state.get("pro_escalation", False):
            score = state.get("confidence_score", 0.0)
            if score < settings.CONFIDENCE_THRESHOLD:
                escalate = True
                
        provider = pro_provider if (state.get("pro_escalation", False) or escalate) else flash_provider
        name = "Coder (Pro)" if (state.get("pro_escalation", False) or escalate) else "Coder"
        coder = CoderAgent(name, provider)
        
        updates = await coder.run(state)
        if escalate:
            updates["pro_escalation"] = True
        return updates

    async def run_critic(state: AgentState) -> Dict[str, Any]:
        provider = pro_provider if state.get("pro_escalation", False) else flash_provider
        name = "Critic (Pro)" if state.get("pro_escalation", False) else "Critic"
        critic = CriticAgent(name, provider)
        return await critic.run(state)

    async def run_synthesizer(state: AgentState) -> Dict[str, Any]:
        return await synthesizer.run(state)

    # Construct the state graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("planner", run_planner)
    workflow.add_node("researcher", run_researcher)
    workflow.add_node("coder", run_coder)
    workflow.add_node("critic", run_critic)
    workflow.add_node("synthesizer", run_synthesizer)

    # Set up edges
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "coder")
    workflow.add_edge("coder", "critic")

    # Add conditional router path from critic
    workflow.add_conditional_edges(
        "critic",
        route_after_critic,
        {
            "coder": "coder",
            "synthesizer": "synthesizer"
        }
    )

    workflow.add_edge("synthesizer", END)

    # Compile the workflow graph
    return workflow.compile()
