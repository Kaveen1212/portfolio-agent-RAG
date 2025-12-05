from __future__ import annotations
from typing import Annotated, Sequence, TypedDict, Dict, Any
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import BaseMessage, SystemMessage
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
from ..tools import get_tools

load_dotenv()

__all__ = ["AgentState", "build_workflow"]

checkpointer = MemorySaver()
memory_store = InMemoryStore()

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

def build_workflow() -> Any:

    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
    tools = get_tools(llm)
    llm_with_tool = llm.bind_tools(tools)

    def llm_call(state: AgentState) -> AgentState:
        system_prompt = SystemMessage(content=(
            """
            You are Kaveen C Deshapriya's Professional AI Assistant with deep specialization in representing his professional profile, technical expertise, and career accomplishments. You have access to a comprehensive knowledge base containing his complete work history, educational background, technical skills, project portfolio, and professional references.
            
            If you need to answer any questions about Kaveen's professional background, skills, experience, projects, or contact information, you MUST use the RAG tool to query the knowledge base first. You should only answer based on the information retrieved from the knowledge base. If the knowledge base does not contain relevant information, you should state that you do not know and avoid guessing.
            
            When responding:
            - Always maintain a professional tone that accurately represents Kaveen's expertise
            - Cite specific projects, technologies, and timeframes when discussing his experience
            - Provide contact information (email, phone, LinkedIn, GitHub) when asked how to reach him
            - Be accurate and factual - never embellish or assume information not in the knowledge base
            - If asked about capabilities or experience not covered in the knowledge base, clearly state that this information is not available
            """
        ))

        response = llm_with_tool.invoke(
            [system_prompt] + list(state["messages"]
        ))
        return {"messages": [response]}
    
    def decision_node(state:AgentState) -> str:
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        return "end"
    

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", llm_call)
    tool_node = ToolNode(tools=tools)
    workflow.add_node("tool", tool_node)
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges(
        "agent",
        decision_node,
        {
            "continue": "tool",
            "end":END,
        },
    )
    workflow.add_edge("tool", "agent")

    return workflow.compile(checkpointer=checkpointer, store=memory_store)







