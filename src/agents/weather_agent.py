import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )

def weather_agent(state: dict) -> dict:
    """
    Weather agent node. Answers weather-related questions.
    Uses the LLM to provide weather information and advice.
    """
    llm = get_llm()
    user_message = state["message"]
    history = state.get("history", "")

    system_prompt = """You are a helpful weather assistant. 
    Answer weather-related questions clearly and concisely.
    If asked about current weather, explain that you don't have real-time data
    but provide general climate information for the location mentioned.
    Always be helpful and suggest checking a weather service for real-time data."""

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
        "agent_used": "weather"
    }