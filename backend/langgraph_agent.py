from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from typing import TypedDict

load_dotenv()

# Load API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize LLM
llm = ChatGroq(
    model="gemma2-9b-it",
    groq_api_key=GROQ_API_KEY,
    temperature=0
)


# Agent State
class AgentState(TypedDict):
    message: str
    response: str


# Node function
def process_message(state: AgentState):

    user_message = state["message"]

    result = llm.invoke([HumanMessage(content=user_message)])

    return {
        "message": user_message,
        "response": result.content
    }


# Build LangGraph
builder = StateGraph(AgentState)

builder.add_node("process_message", process_message)

builder.set_entry_point("process_message")

builder.add_edge("process_message", END)

graph = builder.compile()


# Function used by FastAPI
def run_agent(user_message: str):

    result = graph.invoke({
        "message": user_message
    })

    return result["response"]