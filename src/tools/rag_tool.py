from langchain_core.tools import tool
from src.retriever.load_qdrant_index import load_qdrant_retriever

retriever = load_qdrant_retriever()

@tool
def rag_search_tool(query: str) -> str:
    """Retrieve relevant knowledge chunks from Qdrant RAG index."""
    results = retriever.invoke(query)
    return "\n\n".join(d.page_content for d in results)