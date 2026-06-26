import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )


def intent_router(state: dict) -> dict:
    """
    Router node. Classifies user message and sets the route.
    Routes: weather, search, rag, sql, general
    """
    llm = get_llm()
    user_message = state["message"]

    prompt = """Classify the following user message into exactly one of these categories:
- weather: questions about weather, temperature, forecast, climate
- search: questions about recent news, current events, latest developments, real-time information
- rag: questions about e-commerce policies, product returns, customer behavior, pricing strategy, ML in e-commerce
- sql: questions that require querying a database about customers, orders, products, sales statistics
- general: everything else, explanations, definitions, coding help, general knowledge

Few-shot examples:
"What is the weather in Athens tomorrow?" -> weather
"Who won the Nobel Prize this year?" -> search
"What are the latest AI developments?" -> search
"What is the return policy for electronics?" -> rag
"How does discount affect return rates?" -> rag
"How many customers are from the North region?" -> sql
"What were total sales last month?" -> sql
"Which product has the highest price?" -> sql
"Explain what LangGraph is." -> general
"What is machine learning?" -> general
"Write me a Python function." -> general

User message: {message}

Respond with ONLY the category label, nothing else."""

    response = llm.invoke([HumanMessage(content=prompt.format(message=user_message))])
    route = response.content.strip().lower()

    # Validate route
    valid_routes = ["weather", "search", "rag", "sql", "general"]
    if route not in valid_routes:
        route = "general"

    return {
        **state,
        "route": route
    }


def get_route(state: dict) -> str:
    """Extract route from state for LangGraph conditional edges."""
    return state.get("route", "general")