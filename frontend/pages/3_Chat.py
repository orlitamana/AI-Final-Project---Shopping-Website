import streamlit as st

from api_client import get, post, is_logged_in
from theme import inject_theme

st.set_page_config(page_title="Home For You – Chat Assistant", page_icon="💬", layout="wide")
inject_theme()
st.title("💬 AI Shopping Assistant")

if not is_logged_in():
    st.warning("Please log in from the main page to chat with the assistant.")
    st.stop()

try:
    status = get("/chat/status")
except RuntimeError as e:
    st.error(str(e))
    st.stop()

st.caption(f"Prompts used: {status['prompts_used']} / {status['limit']} "
           f"· Remaining: {status['prompts_remaining']}")

if "chat_log" not in st.session_state:
    try:
        history = get("/chat/history")
        st.session_state["chat_log"] = [{"role": m["role"], "content": m["content"]} for m in history]
    except RuntimeError:
        st.session_state["chat_log"] = []

for msg in st.session_state["chat_log"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if status["prompts_remaining"] <= 0:
    st.error("You have used all your prompts for this session. Please come back later.")
else:
    prompt = st.chat_input("Ask about our products (e.g. 'What is the size of the basketball?')")
    if prompt:
        st.session_state["chat_log"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        try:
            resp = post("/chat/message", json={"message": prompt})
            reply = resp["reply"]
            st.session_state["chat_log"].append({"role": "assistant", "content": reply})
            with st.chat_message("assistant"):
                st.write(reply)
            st.rerun()
        except RuntimeError as e:
            st.error(str(e))
