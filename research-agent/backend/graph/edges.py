from langgraph.types import Send
from .state import AgentState

def route_to_searches(state: AgentState):
    """
    Fan out to multiple search agents, one per sub-question.
    This enables parallel web searches.
    """
    sub_questions = state.get("sub_questions", [])
    return [
        Send("search_node", {**state, "sub_questions": [q]})
        for q in sub_questions
    ]

def route_after_critic(state: AgentState) -> str:
    """
    After critic evaluation, either re-plan (if confidence is low)
    or proceed to generate the final report.
    """
    needs_replan = state.get("needs_replan", False)
    replan_count = state.get("replan_count", 0)

    if needs_replan and replan_count < 2:
        return "planner_node"
    return "reporter_node"
