from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    # The original task input
    task: str
    
    # Message log / trajectory steps
    messages: List[Dict[str, Any]]
    
    # Current plan or sub-tasks
    plan: Optional[str]
    
    # Collected research materials
    research_results: Optional[str]
    
    # Code generated or being refined
    code: Optional[str]
    
    # Evaluation or critic feedback
    critic_feedback: Optional[str]
    
    # Router score for the output quality (0.0 to 1.0)
    confidence_score: float
    
    # Tracks if the task has escalated to the high-tier model (Pro)
    pro_escalation: bool
    
    # Final consolidated output/response
    final_output: Optional[str]
    
    # Contextual metadata/options
    metadata: Dict[str, Any]
