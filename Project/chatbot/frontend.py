"""
Streamlit frontend for the LangGraph chatbot.

Run with:  streamlit run frontend.py
"""

import streamlit as st

import backend

TOOL_LABELS = {
    "get_weather": "🌦️ Weather",
    "calculator": "🧮 Calculator",
    "rag_tool": "📄 PDF search",
    "tavily_search": "🌐 Web search",
}

st.set_page_config(page_title="LangGraph Chatbot", page_icon="🤖")


# ---------- session state ----------
if "thread_id" not in st.session_state:
    st.session_state.thread_id = backend.new_thread_id()
if "history" not in st.session_state:
    st.session_state.history = []  # [{"role", "content", "tools"}]
if "ingested_files" not in st.session_state:
    st.session_state.ingested_files = set()


def render_tools(tools_used):
    if tools_used:
        labels = [TOOL_LABELS.get(t, t) for t in tools_used]
        st.caption("Used: " + " · ".join(labels))


# ---------- sidebar ----------
with st.sidebar:
    st.header("📄 Documents")
    uploaded = st.file_uploader("Upload a PDF to chat with", type="pdf")

    if uploaded is not None:
        file_key = f"{uploaded.name}-{uploaded.size}"
        if file_key not in st.session_state.ingested_files:
            with st.spinner("Reading and indexing PDF..."):
                try:
                    chunks = backend.upload_pdf(uploaded.getvalue(), uploaded.name)
                    st.session_state.ingested_files.add(file_key)
                    st.success(f"Indexed {uploaded.name} ({chunks} chunks)")
                except Exception as error:
                    st.error(f"Could not process PDF: {error}")
        else:
            st.success(f"{uploaded.name} is indexed")

    st.divider()
    if st.button("➕ New chat", use_container_width=True):
        st.session_state.thread_id = backend.new_thread_id()
        st.session_state.history = []
        st.rerun()

    st.caption(f"Thread: {st.session_state.thread_id[:8]}")


# ---------- chat area ----------
st.title("🤖 LangGraph Chatbot")
st.caption("Ask anything — it can search the web, check weather, calculate, and read your PDFs.")

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        render_tools(message.get("tools"))

prompt = st.chat_input("Type your message...")

if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                result = backend.chat(prompt, st.session_state.thread_id)
                reply, tools_used = result["reply"], result["tools_used"]
            except Exception as error:
                reply, tools_used = f"⚠️ Something went wrong: {error}", []

        st.markdown(reply)
        render_tools(tools_used)

    st.session_state.history.append(
        {"role": "assistant", "content": reply, "tools": tools_used}
    )
