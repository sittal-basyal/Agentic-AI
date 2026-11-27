from langgraph.graph import StateGraph , START , END
from typing import TypedDict , Annotated
from langchain_core.messages import BaseMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import add_messages
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from langchain.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition 
import requests
import os

load_dotenv()

# tools

search_tool = TavilySearch(
    max_results=3,
    topic="general",
)
API_KEY = os.getenv("OPENWEATHER_API_KEY")

@tool
def get_weather(city:str)->str:
    '''Get the current wweather of the given city'''
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)
    data = response.json()
    if response.status_code != 200:
        return f"Error: {data.get('message' ,'Something went wrong.')}"

    temp = data['main']['temp']
    desc = data['weather'][0]['description']
    return f"Weather is {city} :{desc} {temp}°C"


@tool
def calculator(first_num:float , second_num : float , operation :  str)->dict:
    '''Perform basic arithmetic mathematical operations on the two number : add , sub , mul , div '''
    try :
        if operation == 'add':
            return first_num+second_num
        elif operation == 'sub':
            return first_num-second_num
        elif operation == 'mul':
            return first_num*second_num
        elif operation=='div':
            if second_num==0:
                return {"error":"Division by zero not allowed"}
            return first_num/second_num
        else:
            return {"error":"Unsupported operation"}

    except Exception as error:
        return {"error": str(error)}

    
tools = [
    get_weather , search_tool,calculator
]


llm = init_chat_model("groq:openai/gpt-oss-20b")

# llm aware of tools 

llm_with_tools = llm.bind_tools(tools=tools)

# state

class chat_state(TypedDict):
    messages : Annotated[list[BaseMessage],add_messages]

# node implementation


def chat_node(state:chat_state)->chat_state:
    messages = state['messages']
    response = llm_with_tools.invoke(messages)
    return {'messages':[response]}

#graph
graph = StateGraph(chat_state)


#graph_node
graph.add_node('chat_node',chat_node)
graph.add_node('tools',ToolNode(tools=tools))

#graph_edge
graph.add_edge(START, 'chat_node')
graph.add_conditional_edges(
    'chat_node',
    tools_condition
)
graph.add_edge('tools','chat_node')


#checkpointer
checkpointer = InMemorySaver()

chatbot = graph.compile(checkpointer=checkpointer)