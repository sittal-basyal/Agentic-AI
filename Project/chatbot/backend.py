"""
Backend for the LangGraph chatbot.

Plain Python only (standard library + the existing modules) - no web
framework. The Streamlit frontend simply imports and calls these functions.
"""

import os
import tempfile
import uuid

# config must be imported first: it loads the .env file so every API key
# is available before the LLM / embedding / search clients are created.
import config

# langchain-google-genai looks for GOOGLE_API_KEY; the project stores the
# key as GEMINI_API_KEY, so mirror it if needed.
if config.GEMINI_API_KEY:
    os.environ.setdefault("GOOGLE_API_KEY", config.GEMINI_API_KEY)

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from graph.builder import build_graph
from rag.ingestion.pipeline import ingest_pdf


# The compiled graph is built once and reused. Its in-memory checkpointer
# is what remembers each conversation (thread) between messages.
_chatbot = None


def _get_chatbot():
    global _chatbot
    if _chatbot is None:
        _chatbot = build_graph()
    return _chatbot


def new_thread_id() -> str:
    """Create an id for a fresh conversation."""
    return uuid.uuid4().hex


def _text_of(message) -> str:
    """Return a message's content as plain text."""
    content = message.content
    if isinstance(content, str):
        return content
    # Some providers return a list of content blocks
    return "".join(
        block.get("text", "") if isinstance(block, dict) else str(block)
        for block in content
    )


def chat(user_message: str, thread_id: str) -> dict:
    """
    Send one user message through the graph.

    Returns:
        {"reply": str, "tools_used": [tool names called during this turn]}
    """
    result = _get_chatbot().invoke(
        {"messages": [HumanMessage(content=user_message)]},
        config={"configurable": {"thread_id": thread_id}},
    )

    messages = result["messages"]

    # Only look at messages produced after the latest user message
    last_human = max(
        i for i, m in enumerate(messages) if isinstance(m, HumanMessage)
    )
    this_turn = messages[last_human + 1:]

    tools_used = []
    for m in this_turn:
        if isinstance(m, ToolMessage) and m.name and m.name not in tools_used:
            tools_used.append(m.name)

    final_ai = next(
        (m for m in reversed(this_turn) if isinstance(m, AIMessage)), None
    )
    reply = _text_of(final_ai) if final_ai else ""

    return {"reply": reply, "tools_used": tools_used}


def upload_pdf(file_bytes: bytes, filename: str) -> int:
    """
    Ingest an uploaded PDF into the vector store.

    Returns the number of chunks stored.
    """
    # The loader needs a real file path, so write the bytes to a temp file
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        return ingest_pdf(tmp_path, original_filename=filename)
    finally:
        os.remove(tmp_path)
