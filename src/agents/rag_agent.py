import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from src.tools.rag_tool import rag_search


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )


def rag_agent(state: dict) -> dict:
    """
    RAG agent node. Answers questions from the knowledge base.
    """
    llm = get_llm()
    user_message = state["message"]
    history = state.get("history", "")

    # Step 1: Retrieve relevant chunks
    retrieved_context = rag_search(user_message)

    # Step 2: Generate answer based on retrieved context
    system_prompt = """You are a helpful assistant with access to an internal knowledge base about e-commerce.
    Answer the user's question based ONLY on the provided context chunks.
    Always mention which document the information comes from.
    If the context does not contain enough information to answer the question, say so clearly.
    Do not make up information that is not in the provided context."""

    context = f"Retrieved Context:\n{retrieved_context}\n\nUser Question: {user_message}"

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
        "agent_used": "rag"
    }