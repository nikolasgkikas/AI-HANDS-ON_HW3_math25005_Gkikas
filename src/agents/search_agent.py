import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from src.tools.search_tool import web_search


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )


def search_agent(state: dict) -> dict:
    """
    Search agent node. Retrieves web results and generates grounded answers.
    """
    llm = get_llm()
    user_message = state["message"]
    history = state.get("history", "")

    # Step 1: Search the web
    search_results = web_search(user_message)

    # Step 2: Generate answer based on search results
    system_prompt = """You are a helpful research assistant with access to web search results.
    Answer the user's question based ONLY on the provided search results.
    Always cite your sources by mentioning the title or URL.
    If the search results don't contain enough information, say so clearly.
    Do not make up information that is not in the search results."""

    context = f"Search Results:\n{search_results}\n\nUser Question: {user_message}"

    messages = []
    if history:
        messages.append(SystemMessage(content=system_prompt + f"\n\n{history}"))
    else:
        messages.append(SystemMessage(content=system_prompt))

    messages.append(HumanMessage(content=context))

    response = llm.invoke(messages)

    return {
        **state,
        "response": response.content,
        "agent_used": "search"
    }