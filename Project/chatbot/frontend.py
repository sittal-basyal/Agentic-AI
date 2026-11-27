
import streamlit as st
from backend import chatbot
from langchain_core.messages import HumanMessage, AIMessage

# Page configuration
st.set_page_config(
    page_title="LangGraph AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "streamlit-session-1"


# Sidebar
with st.sidebar:
    st.title("🤖 AI Chatbot")
    st.write("Powered by LangGraph")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.thread_id = str(
            __import__("uuid").uuid4()
        )
        st.rerun()


# Main interface
st.title("💬 LangGraph Chatbot")
st.caption("Ask me anything. I can search the web, calculate and check weather.")

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# User input
user_input = st.chat_input("Type your message here...")

if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            config = {
                "configurable": {
                    "thread_id": st.session_state.thread_id
                }
            }

            response = chatbot.invoke(
                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },
                config=config
            )

            ai_response = response["messages"][-1].content

            st.markdown(ai_response)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response
    })
