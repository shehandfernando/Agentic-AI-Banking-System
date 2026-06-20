from typing import TypedDict, Optional, List

class AgentState(TypedDict):
    user_request: str
    task_category: Optional[str]
    action_plan: Optional[str]
    tools_to_use: List[str]
    retrieved_data: Optional[str]
    draft_response: Optional[str]
    is_valid: bool
    retry_count: int
    risk_level: Optional[str]
    confidence_score: float
    requires_human: bool
    final_response: Optional[str]