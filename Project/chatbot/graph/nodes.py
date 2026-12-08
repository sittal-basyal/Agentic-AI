
from prompts.system_prompt import SYSTEM_MESSAGE
from graph.state import ChatState
from llm.model import llm_with_tools

def chat_node(state: ChatState):

    messages = [
        SYSTEM_MESSAGE,
        *state["messages"]
    ]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }
