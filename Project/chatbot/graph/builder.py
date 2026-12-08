from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition

from graph.state import ChatState
from graph.nodes import chat_node
from graph.checkpointer import get_checkpointer
from tools.registry import tools


def build_graph():

    graph = StateGraph(ChatState)

    # Register nodes
    graph.add_node("chat_node", chat_node)
    graph.add_node("tools", ToolNode(tools=tools))

    # Define edges
    graph.add_edge(START, "chat_node")

    graph.add_conditional_edges(
        "chat_node",
        tools_condition
    )

    graph.add_edge("tools", "chat_node")

    # Compile graph
    chatbot = graph.compile(
        checkpointer=get_checkpointer()
    )

    return chatbot