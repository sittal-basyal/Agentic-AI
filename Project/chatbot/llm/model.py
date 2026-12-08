from langchain.chat_models import init_chat_model

from tools.registry import tools


llm = init_chat_model(
    "groq:openai/gpt-oss-20b"
)

llm_with_tools = llm.bind_tools(tools)
