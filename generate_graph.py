"""Script to generate the LangGraph visualization."""
from dotenv import load_dotenv
load_dotenv()

from src.graph import app

# Generate and save the graph visualization
try:
    graph_png = app.get_graph().draw_mermaid_png()
    with open("results/graph.png", "wb") as f:
        f.write(graph_png)
    print("Graph saved to results/graph.png")
except Exception as e:
    print(f"Could not generate PNG: {e}")
    # Fallback: save as mermaid text
    mermaid = app.get_graph().draw_mermaid()
    with open("results/graph.mmd", "w") as f:
        f.write(mermaid)
    print("Graph saved as mermaid text to results/graph.mmd")
    print(mermaid)