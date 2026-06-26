import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from src.tools.sql_tool import execute_sql, get_schema


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )


def sql_agent(state: dict) -> dict:
    """
    SQL agent node. Translates natural language to SQL and executes it.
    Pipeline: question -> generate SQL -> validate -> execute -> explain
    """
    llm = get_llm()
    user_message = state["message"]
    history = state.get("history", "")

    schema = get_schema()

    # Step 1: Generate SQL from natural language
    sql_generation_prompt = f"""You are an expert SQL query generator for SQLite.
Given the database schema below, generate a SQL SELECT query to answer the user's question.

{schema}

Rules:
- Generate ONLY the SQL query, nothing else
- Use only SELECT statements
- Do not use DROP, DELETE, UPDATE, INSERT, ALTER, or TRUNCATE
- Make sure the query is valid SQLite syntax
- Use proper table joins when needed

User question: {user_message}

SQL query:"""

    messages = [HumanMessage(content=sql_generation_prompt)]
    sql_response = llm.invoke(messages)
    generated_sql = sql_response.content.strip()

    # Clean up the SQL (remove markdown code blocks if present)
    if "```sql" in generated_sql:
        generated_sql = generated_sql.split("```sql")[1].split("```")[0].strip()
    elif "```" in generated_sql:
        generated_sql = generated_sql.split("```")[1].split("```")[0].strip()

    # Step 2: Execute SQL (includes validation)
    sql_result = execute_sql(generated_sql)

    # Step 3: Generate natural language answer
    explanation_prompt = f"""You are a helpful data analyst assistant.
The user asked: "{user_message}"

The following SQL query was generated and executed:
{generated_sql}

The query returned these results:
{sql_result}

Please provide a clear, natural language explanation of the results.
If there was an error, explain what went wrong in simple terms."""

    history_prefix = history if history else ""
    final_messages = []
    if history_prefix:
        final_messages.append(SystemMessage(content=f"Previous conversation:\n{history_prefix}"))
    final_messages.append(HumanMessage(content=explanation_prompt))

    final_response = llm.invoke(final_messages)

    return {
        **state,
        "response": final_response.content,
        "agent_used": "sql",
        "sql_query": generated_sql,
        "sql_result": sql_result
    }