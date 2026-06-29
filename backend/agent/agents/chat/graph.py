"""Sub-graph definition for the general chat handler.

A simple graph that processes user messages through an LLM with
context tools for answering questions about the migration session.

Flow:
    respond → END

Requirements: 7.1
"""

from typing import Annotated, Any, Optional

from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph import END, START, StateGraph, add_messages
from typing_extensions import TypedDict

from agent.llm import get_chat_llm

from .prompts import CHAT_HANDLER_SYSTEM_PROMPT
from .tools import chat_tools


# ---------------------------------------------------------------------------
# Chat State
# ---------------------------------------------------------------------------


class ChatState(TypedDict):
    """State for the chat handler sub-graph.

    Attributes:
        messages: Conversation history (uses add_messages reducer).
        session_id: Current session identifier for context retrieval.
        current_phase: Current migration phase for context.
        error: Error message if the LLM call failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    session_id: str
    current_phase: Optional[str]
    error: Optional[str]


# ---------------------------------------------------------------------------
# Node Functions
# ---------------------------------------------------------------------------


async def respond(state: ChatState) -> dict[str, Any]:
    """Process the user message and generate a response.

    Calls the chat LLM with context tools bound, allowing it to
    retrieve session information to answer questions.

    Args:
        state: The current chat state.

    Returns:
        State update with the LLM response message.
    """
    messages = state.get("messages", [])

    # Prepend system prompt
    system = SystemMessage(content=CHAT_HANDLER_SYSTEM_PROMPT)
    full_messages = [system] + list(messages)

    try:
        llm = get_chat_llm()
        llm_with_tools = llm.bind_tools(chat_tools)
        response = await llm_with_tools.ainvoke(full_messages)
        return {"messages": [response]}
    except Exception as e:
        from langchain_core.messages import AIMessage

        error_msg = f"I'm having trouble processing your request: {e}"
        return {
            "messages": [AIMessage(content=error_msg)],
            "error": str(e),
        }


# ---------------------------------------------------------------------------
# Graph Definition
# ---------------------------------------------------------------------------


def build_chat_graph() -> StateGraph:
    """Build the chat handler sub-graph (uncompiled).

    A simple single-node graph that processes messages through the LLM.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(ChatState)

    # Single node: respond to user
    graph.add_node("respond", respond)

    # Wire edges
    graph.add_edge(START, "respond")
    graph.add_edge("respond", END)

    return graph


# Pre-built compiled sub-graph for direct import
chat_subgraph = build_chat_graph().compile()
