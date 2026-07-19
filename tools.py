"""
tools.py
--------
Wraps the RAG retriever as a LangChain agent tool named `clinic_policy_search`.
"""

from langchain_core.tools.retriever import create_retriever_tool

from rag_pipeline import get_retriever

TOOL_NAME = "clinic_policy_search"
TOOL_DESCRIPTION = (
    "Use this tool to search healthcare clinic policies about appointments, "
    "doctor schedules, lab tests, fees, medicine refills, emergencies, and "
    "report collection."
)


def build_clinic_tool(k: int = 4):
    """Build and return the clinic_policy_search retriever tool."""
    retriever = get_retriever(k=k)
    tool = create_retriever_tool(
        retriever,
        name=TOOL_NAME,
        description=TOOL_DESCRIPTION,
    )
    return tool
