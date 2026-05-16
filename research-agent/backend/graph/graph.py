from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes import (
    planner_node, search_node, extractor_node,
    synthesizer_node, critic_node, reporter_node
)
from .edges import route_after_critic

def build_graph():
    """
    Build and compile the LangGraph research agent.

    The graph flows:
    1. Planner decomposes query into sub-questions
    2. Search node searches for all sub-questions sequentially
    3. Extractor pulls structured facts from search results
    4. Synthesizer integrates facts into coherent narrative
    5. Critic evaluates quality and decides if re-planning is needed
    6. If confidence low, loop back to planner (max 2 times)
    7. Otherwise, reporter generates final structured report
    """
    graph = StateGraph(AgentState)

    # Add all nodes
    graph.add_node("planner_node", planner_node)
    graph.add_node("search_node", search_node)
    graph.add_node("extractor_node", extractor_node)
    graph.add_node("synthesizer_node", synthesizer_node)
    graph.add_node("critic_node", critic_node)
    graph.add_node("reporter_node", reporter_node)

    # Set entry point
    graph.set_entry_point("planner_node")

    # Simple linear flow (no more parallel searches)
    graph.add_edge("planner_node", "search_node")
    graph.add_edge("search_node", "extractor_node")
    graph.add_edge("extractor_node", "synthesizer_node")
    graph.add_edge("synthesizer_node", "critic_node")

    # Conditional: re-plan or generate report
    graph.add_conditional_edges(
        "critic_node",
        route_after_critic,
        {
            "planner_node": "planner_node",
            "reporter_node": "reporter_node"
        }
    )

    # End at reporter
    graph.add_edge("reporter_node", END)

    return graph.compile()
