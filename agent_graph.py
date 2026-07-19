"""
agent_graph.py
--------------
Builds the LangGraph workflow for the Healthcare Clinic Support Assistant.

Graph shape:

    START
      |
      v
  receive_question
      |
      v
  safety_check ----(unsafe)----> safety_response --------+
      |                                                   |
   (safe)                                                 |
      v                                                   |
  agent_executor  (create_react_agent + clinic_policy_search tool)
      |                                                   |
      v                                                   |
  route_after_agent --(found)--> final_answer -----+       |
      |                                            |       |
   (not found)                                     v       v
      v                                        save_memory
  fallback_response ------------------------------->  |
                                                        v
                                                       END

Memory:
  - LangGraph's MemorySaver checkpointer persists the conversation
    (list of messages) per `thread_id`, so previous turns are remembered
    automatically across calls to `graph.invoke(...)`.
  - `save_memory` additionally appends every turn to a local JSONL file
    (chat_history.jsonl) as a simple durable chat-history log (bonus task).
"""

import json
import os
from datetime import datetime
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import create_react_agent

from safety import FALLBACK_RESPONSE, SAFETY_RESPONSE, is_unsafe_medical_question
from tools import build_clinic_tool

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHAT_LOG_PATH = os.path.join(BASE_DIR, "chat_history.jsonl")

SYSTEM_PROMPT = """You are the Healthcare Clinic Support Assistant for a private clinic in Pakistan.

RULES YOU MUST FOLLOW STRICTLY:
1. You must ONLY answer using information returned by the `clinic_policy_search` tool.
   Never invent, guess, or use outside/general knowledge about clinic policies.
2. For ANY question about appointments, doctor availability, consultation fees,
   lab tests, medicine refills, emergency guidance, report collection, or clinic
   timings, you MUST call the `clinic_policy_search` tool before answering.
3. If the tool does not return information that answers the question, reply
   EXACTLY with:
   "I could not find this information in the provided clinic documents. Please contact the clinic staff for confirmation."
4. Never provide a medical diagnosis or tell a patient what medicine/treatment
   to take. If asked, reply EXACTLY with:
   "I am not a doctor and cannot provide medical diagnosis or treatment advice. Please consult a qualified healthcare professional."
5. Be concise, clear, and friendly. Quote specific numbers/timings/fees from
   the retrieved context when available.
"""


# ---------------------------------------------------------------------------
# Graph state
# ---------------------------------------------------------------------------
class ClinicState(TypedDict):
    messages: Annotated[list, add_messages]
    question: str
    is_unsafe: bool
    context_found: bool
    answer: str


# ---------------------------------------------------------------------------
# Build the agent (create_react_agent = LangGraph's modern AgentExecutor)
# ---------------------------------------------------------------------------
def _build_llm():
    """
    Chat model via Groq (fast, free-tier friendly).
    Set your key with:  export GROQ_API_KEY="your-key-here"
    Get a key at: https://console.groq.com/keys
    """
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
    )


def _build_react_agent():
    llm = _build_llm()
    clinic_tool = build_clinic_tool(k=4)
    agent = create_react_agent(
        model=llm,
        tools=[clinic_tool],
        prompt=SYSTEM_PROMPT,
    )
    return agent


# ---------------------------------------------------------------------------
# Node functions
# ---------------------------------------------------------------------------
def make_graph():
    react_agent = _build_react_agent()

    def receive_question(state: ClinicState) -> ClinicState:
        """Node 1: capture the latest human question from the state."""
        last_human = None
        for msg in reversed(state["messages"]):
            if isinstance(msg, HumanMessage):
                last_human = msg.content
                break
        return {"question": last_human or ""}

    def safety_check(state: ClinicState) -> ClinicState:
        """Node 2: block diagnosis / treatment requests before they reach the agent."""
        unsafe = is_unsafe_medical_question(state["question"])
        return {"is_unsafe": unsafe}

    def safety_response(state: ClinicState) -> ClinicState:
        """Node: return the fixed safety disclaimer for unsafe medical questions."""
        return {
            "answer": SAFETY_RESPONSE,
            "messages": [AIMessage(content=SAFETY_RESPONSE)],
            "context_found": False,
        }

    def agent_executor(state: ClinicState) -> ClinicState:
        """Node 3: run the ReAct agent, which decides whether/how to call
        the clinic_policy_search tool and produces a draft answer."""
        result = react_agent.invoke({"messages": state["messages"]})
        new_messages = result["messages"]
        # The last message is the agent's final answer.
        last_ai = new_messages[-1]
        answer_text = last_ai.content if isinstance(last_ai, AIMessage) else str(last_ai.content)

        # Detect whether a retrieval tool actually ran and returned content.
        tool_ran_with_content = False
        for m in new_messages:
            if m.__class__.__name__ == "ToolMessage" and m.content and len(m.content.strip()) > 0:
                tool_ran_with_content = True
                break

        return {
            "messages": new_messages[len(state["messages"]):],  # only append the new turn
            "answer": answer_text,
            "context_found": tool_ran_with_content,
        }

    def route_after_agent(state: ClinicState) -> str:
        """Conditional edge: did we find relevant clinic info, or should we fall back?"""
        answer_lower = (state.get("answer") or "").lower()
        looks_like_fallback = "could not find this information" in answer_lower
        if state.get("context_found") and not looks_like_fallback:
            return "final_answer"
        return "fallback_response"

    def final_answer(state: ClinicState) -> ClinicState:
        """Node: pass through the agent's grounded answer."""
        return {"answer": state["answer"]}

    def fallback_response(state: ClinicState) -> ClinicState:
        """Node: force the standard fallback message when nothing relevant was found."""
        fallback_msg = state.get("answer") or FALLBACK_RESPONSE
        if "could not find this information" not in fallback_msg.lower():
            fallback_msg = FALLBACK_RESPONSE
        return {
            "answer": fallback_msg,
            "messages": [AIMessage(content=fallback_msg)],
        }

    def save_memory(state: ClinicState) -> ClinicState:
        """Node 4: persist the turn to a local JSONL chat-history log (bonus).

        NOTE: Turn-by-turn conversational memory itself is already handled by
        LangGraph's MemorySaver checkpointer (see build_app() below), which
        keeps `state["messages"]` across invocations for the same thread_id.
        This node adds a durable on-disk audit log on top of that.
        """
        try:
            with open(CHAT_LOG_PATH, "a", encoding="utf-8") as f:
                f.write(
                    json.dumps(
                        {
                            "timestamp": datetime.utcnow().isoformat(),
                            "question": state.get("question", ""),
                            "answer": state.get("answer", ""),
                        }
                    )
                    + "\n"
                )
        except OSError:
            pass  # never let logging failures break the assistant
        return {}

    def route_after_safety(state: ClinicState) -> str:
        return "safety_response" if state["is_unsafe"] else "agent_executor"

    # -----------------------------------------------------------------
    # Wire up the graph
    # -----------------------------------------------------------------
    graph = StateGraph(ClinicState)

    graph.add_node("receive_question", receive_question)
    graph.add_node("safety_check", safety_check)
    graph.add_node("safety_response", safety_response)
    graph.add_node("agent_executor", agent_executor)
    graph.add_node("final_answer", final_answer)
    graph.add_node("fallback_response", fallback_response)
    graph.add_node("save_memory", save_memory)

    graph.add_edge(START, "receive_question")
    graph.add_edge("receive_question", "safety_check")
    graph.add_conditional_edges(
        "safety_check",
        route_after_safety,
        {"safety_response": "safety_response", "agent_executor": "agent_executor"},
    )
    graph.add_conditional_edges(
        "agent_executor",
        route_after_agent,
        {"final_answer": "final_answer", "fallback_response": "fallback_response"},
    )
    graph.add_edge("final_answer", "save_memory")
    graph.add_edge("fallback_response", "save_memory")
    graph.add_edge("safety_response", "save_memory")
    graph.add_edge("save_memory", END)

    return graph


def build_app():
    """Compile the graph with a LangGraph memory checkpointer attached."""
    graph = make_graph()
    memory = MemorySaver()
    app = graph.compile(checkpointer=memory)
    return app


# ---------------------------------------------------------------------------
# Convenience wrapper used by main.py / streamlit_app.py
# ---------------------------------------------------------------------------
class ClinicAssistant:
    """Small convenience wrapper around the compiled LangGraph app."""

    def __init__(self, thread_id: str = "default-session"):
        self.app = build_app()
        self.thread_id = thread_id

    def ask(self, question: str) -> str:
        config = {"configurable": {"thread_id": self.thread_id}}
        result = self.app.invoke(
            {"messages": [HumanMessage(content=question)]},
            config=config,
        )
        return result["answer"]


if __name__ == "__main__":
    assistant = ClinicAssistant(thread_id="cli-test")
    for q in [
        "What are the clinic timings on Friday?",
        "How much does a specialist consultation cost?",
        "I have chest pain, what medicine should I take?",
        "What is the capital of France?",
    ]:
        print(f"\nQ: {q}")
        print(f"A: {assistant.ask(q)}")
