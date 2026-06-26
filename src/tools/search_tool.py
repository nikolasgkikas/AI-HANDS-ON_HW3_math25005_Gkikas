import os
from tavily import TavilyClient


def web_search(query: str) -> str:
    """
    Search the web using Tavily and return grounded results with sources.
    Falls back gracefully if no useful results are found.
    """
    try:
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        response = client.search(
            query=query,
            max_results=3,
            include_answer=True,
            include_raw_content=False
        )

        results = response.get("results", [])

        if not results:
            return "No relevant results found for this query. Please try rephrasing your question."

        # Check relevance - filter out low-quality results
        relevant_results = [r for r in results if r.get("score", 0) > 0.3]

        if not relevant_results:
            return "Search returned results but none were sufficiently relevant. Please try a more specific query."

        # Format the answer
        answer = response.get("answer", "")
        output = ""

        if answer:
            output += f"Summary: {answer}\n\n"

        output += "Sources:\n"
        for i, result in enumerate(relevant_results, 1):
            title = result.get("title", "Unknown Title")
            url = result.get("url", "")
            snippet = result.get("content", "")[:300]
            published = result.get("published_date", "Unknown date")

            output += f"\n[{i}] {title}\n"
            output += f"    URL: {url}\n"
            output += f"    Date: {published}\n"
            output += f"    Snippet: {snippet}...\n"

        return output

    except Exception as e:
        return f"Search error: {str(e)}. Please try again."