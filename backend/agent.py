import os
from datetime import datetime
from typing import List, Optional

from langchain_core.messages import AIMessage, AnyMessage, SystemMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from sqlalchemy.orm import Session

from database import SessionLocal
from models import HCPInteraction


@tool
def log_interaction_tool(
    hcp_name: str,
    interaction_type: Optional[str] = None,
    topics: Optional[str] = None,
    notes: Optional[str] = None,
) -> str:
    """Log a new HCP interaction with minimal required details."""
    db: Session = SessionLocal()
    try:
        now = datetime.now()
        interaction = HCPInteraction(
            hcp_name=hcp_name,
            date=now.date(),
            time=now.time().replace(microsecond=0),
            interaction_type=interaction_type,
            topics=topics,
            notes=notes,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return f"Logged interaction with id={interaction.id} for {interaction.hcp_name}"
    finally:
        db.close()


@tool
def edit_interaction_tool(
    interaction_id: int,
    notes: Optional[str] = None,
    outcome: Optional[str] = None,
) -> str:
    """Edit notes and outcome for an existing interaction."""
    db: Session = SessionLocal()
    try:
        interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
        if not interaction:
            return f"Interaction {interaction_id} not found."
        if notes is not None:
            interaction.notes = notes
        if outcome is not None:
            interaction.outcome = outcome
        db.commit()
        return f"Updated interaction {interaction_id}."
    finally:
        db.close()


@tool
def get_interaction_tool(interaction_id: int) -> str:
    """Fetch a single interaction by id."""
    db: Session = SessionLocal()
    try:
        interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
        if not interaction:
            return f"Interaction {interaction_id} not found."
        return (
            f"Interaction {interaction.id} with {interaction.hcp_name} "
            f"type={interaction.interaction_type}, topics={interaction.topics}, "
            f"outcome={interaction.outcome}, notes={interaction.notes}"
        )
    finally:
        db.close()


@tool
def list_interactions_tool(limit: int = 10) -> str:
    """List the most recent interactions (up to `limit`)."""
    db: Session = SessionLocal()
    try:
        rows = (
            db.query(HCPInteraction)
            .order_by(HCPInteraction.created_at.desc())
            .limit(limit)
            .all()
        )
        if not rows:
            return "No interactions found."
        parts = []
        for r in rows:
            parts.append(
                f"{r.id}: {r.hcp_name} - {r.interaction_type} - outcome={r.outcome}"
            )
        return "\n".join(parts)
    finally:
        db.close()


@tool
def suggest_follow_up_tool(interaction_id: int) -> str:
    """Suggest follow-up actions for a specific interaction."""
    db: Session = SessionLocal()
    try:
        interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
        if not interaction:
            return f"Interaction {interaction_id} not found."
        prompt = (
            "You are an expert life-sciences field rep assistant. "
            "Given an HCP interaction, propose 2-3 concise follow-up actions.\n\n"
            f"HCP: {interaction.hcp_name}\n"
            f"Interaction Type: {interaction.interaction_type}\n"
            f"Topics: {interaction.topics}\n"
            f"Outcome: {interaction.outcome}\n"
            f"Notes: {interaction.notes}\n"
        )
        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2)
        return llm.invoke(prompt).content
    finally:
        db.close()


def _build_graph():
    tools = [
        log_interaction_tool,
        edit_interaction_tool,
        get_interaction_tool,
        list_interactions_tool,
        suggest_follow_up_tool,
    ]

    system = SystemMessage(
        content=(
            "You are an AI-first CRM assistant for Life Sciences field representatives. "
            "You help log, edit, retrieve, and summarize HCP interactions. "
            "When a user asks to log/edit/list/get/suggest follow-ups, use the available tools. "
            "If required inputs are missing, ask a short follow-up question. "
            "After using tools, clearly confirm what you did and provide the result. "
            "If the user gives you a free-text interaction description, do NOT echo it back. "
            "Instead, respond with ONLY a single JSON object (no extra text, no backticks) "
            "with this exact shape:\n"
            '{\n'
            '  \"doctor_name\": \"...\",\n'
            '  \"clinic\": \"...\",\n'
            '  \"topic\": \"...\",\n'
            '  \"interest_level\": \"...\",\n'
            '  \"outcome\": \"...\",\n'
            '  \"follow_up\": \"...\"\n'
            '}\n'
            "If some fields are not explicitly mentioned, make a brief, reasonable assumption and mark it as such. "
            "Use tools at most once per user request unless explicitly needed."
        )
    )

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3).bind_tools(tools)

    def call_llm(state: MessagesState) -> dict:
        messages: List[AnyMessage] = state["messages"]
        response = llm.invoke([system, *messages])
        return {"messages": [response]}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", call_llm)
    graph.add_node("tools", ToolNode(tools))

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")

    return graph.compile()


_compiled_graph = None


def _get_graph():
    global _compiled_graph
    if _compiled_graph is not None:
        return _compiled_graph
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Missing GROQ_API_KEY environment variable.")
    _compiled_graph = _build_graph()
    return _compiled_graph


def run_agent(user_message: str) -> str:
    """Run the LangGraph agent and return the final assistant text."""
    try:
        graph = _get_graph()
        # Hard-stop accidental infinite tool loops.
        result = graph.invoke(
            {"messages": [{"role": "user", "content": user_message}]},
            config={"recursion_limit": 12},
        )
        messages: List[AnyMessage] = result["messages"]
        for m in reversed(messages):
            if isinstance(m, AIMessage) and getattr(m, "content", None):
                return m.content
        last = messages[-1] if messages else None
        return getattr(last, "content", "") if last is not None else ""
    except Exception as e:
        return (
            "AI agent is not configured yet. "
            "Set the GROQ_API_KEY environment variable and restart the backend. "
            f"Details: {type(e).__name__}: {e}"
        )

