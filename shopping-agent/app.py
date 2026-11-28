"""Streamlit chat UI for the AI shopping agent."""

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from src.agent import create_agent
from src.setup_db import create_database

st.set_page_config(page_title="ShopMate", page_icon="🛒", layout="centered")
create_database()

SAMPLES = [
    "Find me organic honey under $20 with a 4.5+ rating",
    "What organic snacks cost less than $10?",
    "Show me the highest-rated tea",
    "Find a cooking oil under $18",
]

if "conversations" not in st.session_state:
    st.session_state.conversations = {"Chat 1": []}
    st.session_state.active_chat = "Chat 1"
if "agent" not in st.session_state:
    st.session_state.agent = None

with st.sidebar:
    st.title("🛒 ShopMate")
    if st.button("＋  New chat", use_container_width=True, type="primary"):
        name = f"Chat {len(st.session_state.conversations) + 1}"
        st.session_state.conversations[name] = []
        st.session_state.active_chat = name
        st.rerun()
    st.markdown("### Try asking")
    for i, question in enumerate(SAMPLES):
        if st.button(question, key=f"sample_{i}", use_container_width=True):
            st.session_state.pending_question = question
    st.caption("Ask for recommendations, then tell me when you want to place an order.")

st.title("Your AI shopping assistant")
st.caption("Find the right product by price, rating, or preference. Ask to order when you’re ready.")
messages = st.session_state.conversations[st.session_state.active_chat]
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

pending = st.session_state.pop("pending_question", None)
question = st.chat_input("What are you shopping for?") or pending
if question:
    messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            if st.session_state.agent is None:
                st.session_state.agent = create_agent()
            history = [
                HumanMessage(content=m["content"]) if m["role"] == "user" else AIMessage(content=m["content"])
                for m in messages[:-1]
            ]
            with st.spinner("Checking the catalog…"):
                result = st.session_state.agent.invoke(
                    {"messages": [*history, HumanMessage(content=question)]}
                )
                answer = result["messages"][-1].content
                if isinstance(answer, list):
                    answer = "\n".join(
                        block.get("text", "") for block in answer if isinstance(block, dict)
                    ).strip()
        except Exception as exc:
            answer = f"I couldn't complete that request: {exc}"
        st.markdown(answer)
    messages.append({"role": "assistant", "content": answer})
