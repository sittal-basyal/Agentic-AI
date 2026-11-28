from typing import TypedDict, Annotated
import os
import requests

from dotenv import load_dotenv

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_core.tools import tool
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch

from langgraph.graph import StateGraph, START, END, add_messages
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition

import rag

load_dotenv()


# --------------------------------
# 1. API Keys
# --------------------------------

API_KEY = os.getenv("OPENWEATHER_API_KEY")


# --------------------------------
# 2. Weather Tool
# --------------------------------

@tool
def get_weather(city: str) -> str:
    """Get the current weather of a given city."""

    if not API_KEY:
        return "OpenWeather API key is missing."

    url = "https://api.openweathermap.org/data/2.5/weather"

    try:
        response = requests.get(
            url,
            params={
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            },
            timeout=10
        )

        data = response.json()

        if response.status_code != 200:
            return f"Weather error: {data.get('message', 'Unknown error')}"

        temp = data["main"]["temp"]
        description = data["weather"][0]["description"]

        return f"Weather in {city}: {description}, {temp}°C"

    except requests.RequestException as error:
        return f"Weather request failed: {error}"


# --------------------------------
# 3. Calculator Tool
# --------------------------------

@tool
def calculator(
    first_num: float,
    second_num: float,
    operation: str
) -> str:
    """Perform basic arithmetic: add, sub, mul, div."""

    try:

        if operation == "add":
            result = first_num + second_num

        elif operation == "sub":
            result = first_num - second_num

        elif operation == "mul":
            result = first_num * second_num

        elif operation == "div":

            if second_num == 0:
                return "Error: Division by zero is not allowed."

            result = first_num / second_num

        else:
            return "Unsupported operation."

        return str(result)

    except Exception as error:
        return f"Calculator error: {error}"


# --------------------------------
# 4. Tavily Search Tool
# --------------------------------

search_tool = TavilySearch(
    max_results=3,
    topic="general"
)


# --------------------------------
# 5. RAG Tool
# --------------------------------

@tool
def rag_tool(query: str) -> str:
    """Search uploaded PDF documents and retrieve relevant information."""

    vector_store = rag.get_vector_store()

    retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 4}
    )

    docs = retriever.invoke(query)

    if not docs:
        return "No relevant context found in uploaded documents."

    results = []

    for doc in docs:

        
        page = doc.metadata.get("page")
        page_number = page + 1 if isinstance(page, int) else "Unknown"

        results.append(
            f"""
Source: {doc.metadata.get('source', 'Unknown')}
Page: {page_number}

Content:
{doc.page_content}
"""
        )

    return "\n\n".join(results)


# --------------------------------
# 6. Register Tools
# --------------------------------

tools = [
    get_weather,
    search_tool,
    calculator,
    rag_tool
]


# --------------------------------
# 7. Initialize LLM
# --------------------------------

llm = init_chat_model(
    "groq:openai/gpt-oss-20b"
)

llm_with_tools = llm.bind_tools(tools)


# --------------------------------
# 8. Define State
# --------------------------------

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# --------------------------------
# 9. System Message
# --------------------------------

SYSTEM_MESSAGE = SystemMessage(
    content="""
You are an AI assistant with access to tools.

Rules:

1. When the user asks about uploaded PDFs,
   you MUST use rag_tool to retrieve relevant context.

2. Answer document-related questions using
   the retrieved context.

3. If the retrieved context does not contain
   the requested information, clearly say so.

4. Never claim to have read a document if
   you haven't retrieved its content.

5. Use the calculator tool for mathematical
   calculations when appropriate.

6. Use the weather tool for weather-related queries.

7. Use Tavily search for current information
   that requires web searching.

8. For general questions, answer normally.

9. Do not invent information from uploaded documents.
"""
)


# --------------------------------
# 10. Chat Node
# --------------------------------

def chat_node(state: ChatState):

    messages = [
        SYSTEM_MESSAGE,
        *state["messages"]
    ]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }


# --------------------------------
# 11. Build Graph
# --------------------------------

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)

graph.add_node(
    "tools",
    ToolNode(tools=tools)
)


# --------------------------------
# 12. Graph Edges
# --------------------------------

graph.add_edge(START, "chat_node")

graph.add_conditional_edges(
    "chat_node",
    tools_condition
)

graph.add_edge("tools", "chat_node")


# --------------------------------
# 13. Checkpointer
# --------------------------------

checkpointer = InMemorySaver()


# --------------------------------
# 14. Compile Chatbot
# --------------------------------

chatbot = graph.compile(
    checkpointer=checkpointer
)