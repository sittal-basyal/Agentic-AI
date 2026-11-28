
import streamlit as st
import tempfile
import os
import uuid
import hashlib

from backend import chatbot
from rag import ingest_pdf


# --------------------------------
# 1. Page Configuration
# --------------------------------

st.set_page_config(
    page_title="AI Agent Chatbot",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Agent Chatbot")
st.caption("Chat with AI, upload PDFs, search the web and more.")


# --------------------------------
# 2. Session State Initialization
# --------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()


# --------------------------------
# 3. Helper Functions
# --------------------------------

def extract_response(response):
    """Extract readable text from the chatbot response."""

    messages = response.get("messages", [])

    if not messages:
        return "I couldn't generate a response."

    answer = messages[-1].content

    if isinstance(answer, str):
        return answer

    if isinstance(answer, list):
        text_parts = []

        for block in answer:
            if isinstance(block, dict):
                text = block.get("text", "")
                if text:
                    text_parts.append(text)
            elif isinstance(block, str):
                text_parts.append(block)

        return "\n".join(text_parts)

    return str(answer)


def process_pdf(uploaded_file):
    """Save uploaded PDF temporarily and ingest it into ChromaDB."""

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    if file_hash in st.session_state.processed_files:
        st.info(f"{uploaded_file.name} is already processed.")
        return

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            temp_file.write(file_bytes)
            temp_path = temp_file.name

        with st.spinner(f"Processing {uploaded_file.name}..."):

            chunk_count = ingest_pdf(
                temp_path,
                original_filename=uploaded_file.name
            )

        st.session_state.processed_files.add(file_hash)

        st.success(
            f"{uploaded_file.name} processed successfully! "
            f"Stored {chunk_count} chunks."
        )

    except Exception as error:
        st.error(f"Failed to process {uploaded_file.name}: {error}")

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# --------------------------------
# 4. Sidebar
# --------------------------------

with st.sidebar:

    st.header("📄 Upload Documents")

    uploaded_files = st.file_uploader(
        "Upload your PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Process PDFs", use_container_width=True):

        if not uploaded_files:
            st.warning("Please upload at least one PDF.")

        else:
            for uploaded_file in uploaded_files:
                process_pdf(uploaded_file)

    st.divider()

    st.subheader("💬 Conversation")

    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())

        st.rerun()


# --------------------------------
# 5. Display Chat History
# --------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --------------------------------
# 6. Chat Input
# --------------------------------

user_input = st.chat_input("Ask me anything...")

if user_input:

    # Save and display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                response = chatbot.invoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": user_input
                            }
                        ]
                    },
                    config={
                        "configurable": {
                            "thread_id": st.session_state.thread_id
                        }
                    }
                )

                answer = extract_response(response)

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                st.error(f"Something went wrong: {error}")
