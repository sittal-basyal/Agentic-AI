from langgraph.graph import StateGraph , START , END
from typing import TypedDict , Annotated
from langchain_core.messages import BaseMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import add_messages
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

llm = init_chat_model("groq:openai/gpt-oss-20b")

class chat_state(TypedDict):
    messages : Annotated[list[BaseMessage],add_messages]


def chat_node(state:chat_state)->chat_state:
    messages = state['messages']
    response = llm.invoke(messages)
    return {'messages':[response]}

graph = StateGraph(chat_state)

graph.add_node('chat_node',chat_node)
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node',END)

checkpointer = InMemorySaver()
chatbot = graph.compile(checkpointer=checkpointer)