from typing import List
from langchain_core.tools import BaseTool
from .linkdin_update import linkdin_updates
from ..retriever.read_qdrant_index import rag_answer
from .github_profile import get_github_profile

def get_tools(llm=None) -> List[BaseTool]:

    return[linkdin_updates, get_github_profile, rag_answer]

__all__ = ["get_tools"]