import os
from typing import TypedDict
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv
from src.router import intent_router, get_route
from src.agents.weather_agent import weather_agent
from src.agents.search_agent import search_agent
from src.agents.rag_agent import rag_agent
from src.agents.sql_agent import sql_agent
from src.agents.general_agent import general_agent
from src.memory import (
    create_conversation,
    save_message,
    get_conversation_history,
    format_history_for_prompt,
    conversation_exists
)

load_dotenv()


# Define the state schema
class AgentState(TypedDict):
    message: str
    conversation_id: str
    history: str
    route: str
    response: str
    agent_used: str


def load_history_node(state: AgentState) -> AgentState:
    """Load conversation history from database."""
    conversation_id = state["conversation_id"]

    if not conversation_exists(conversation_id):
        create_conversation(conversation_id)

    history = get_conversation_history(conversation_id, n=6)
    formatted_history = format_history_for_prompt(history)

    return {
        **state,
        "history": formatted_history
    }


def save_response_node(state: AgentState) -> AgentState:
    """Save user message and agent response to database."""
    conversation_id = state["conversation_id"]
    save_message(conversation_id, "user", state["message"])
    save_message(conversation_id, "assistant", state["response"])
    return state


def build_graph():
    """Build and compile the LangGraph graph."""
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("load_history", load_history_node)
    graph.add_node("router", intent_router)
    graph.add_node("weather", weather_agent)
    graph.add_node("search", search_agent)
    graph.add_node("rag", rag_agent)
    graph.add_node("sql", sql_agent)
    graph.add_node("general", general_agent)
    graph.add_node("save_response", save_response_node)

    # Set entry point
    graph.set_entry_point("load_history")

    # Connect load_history to router
    graph.add_edge("load_history", "router")

    # Add conditional edges from router to agents
    graph.add_conditional_edges(
        "router",
        get_route,
        {
            "weather": "weather",
            "search": "search",
            "rag": "rag",
            "sql": "sql",
            "general": "general"
        }
    )

    # Connect all agents to save_response
    graph.add_edge("weather", "save_response")
    graph.add_edge("search", "save_response")
    graph.add_edge("rag", "save_response")
    graph.add_edge("sql", "save_response")
    graph.add_edge("general", "save_response")

    # Connect save_response to END
    graph.add_edge("save_response", END)

    # Compile with recursion limit
    return graph.compile()


# Build the graph
app = build_graph()


def run(message: str, conversation_id: str) -> dict:
    """Run the graph with a message and conversation ID."""
    initial_state = {
        "message": message,
        "conversation_id": conversation_id,
        "history": "",
        "route": "",
        "response": "",
        "agent_used": ""
    }

    result = app.invoke(initial_state, {"recursion_limit": 25})
    return {
        "response": result["response"],
        "agent_used": result["agent_used"],
        "route": result["route"]
    }