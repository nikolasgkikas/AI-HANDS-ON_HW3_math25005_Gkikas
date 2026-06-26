import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )


def general_agent(state: dict) -> dict:
    """
    General purpose agent node. Handles questions that don't fit other categories.
    """
    llm = get_llm()
    user_message = state["message"]
    history = state.get("history", "")

    system_prompt = """You are a helpful, knowledgeable AI assistant.
    Answer the user's question clearly and concisely.
    You can help with explanations, definitions, general knowledge,
    coding questions, and any other topics.
    Be friendly and informative."""

    messages = []
    if history:
        messages.append(SystemMessage(content=system_prompt + f"\n\n{history}"))
    else:
        messages.append(SystemMessage(content=system_prompt))

    messages.append(HumanMessage(content=user_message))

    response = llm.invoke(messages)

    return {
        **state,
        "response": response.content,
        "agent_used": "general"
    }