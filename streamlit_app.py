import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
st.set_page_config(page_title="AI Customer Support Copilot", page_icon="🤖")
st.title("🤖 AI Customer Support Copilot")
st.caption("Ask a question about the demo support knowledge base.")
if "messages" not in st.session_state:
    st.session_state.messages = []
with st.sidebar:
    st.header("Controls")
    if st.button("Check API health"):
        try:
            response = requests.get(f"{API_URL}/health", timeout=10)
            response.raise_for_status()
            st.success(response.json())
        except requests.RequestException as exc:
            st.error(f"API unavailable: {exc}")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Retrieved sources"):
                for source in message["sources"]:
                    st.write(f"- {source['title']} (score: {source['score']})")
question = st.chat_input("For example: How do I reset my password?")
if question:
    st.session_state.messages.append({"role":"user","content":question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching knowledge base..."):
            try:
                response = requests.post(f"{API_URL}/chat", json={"question":question}, timeout=120)
                response.raise_for_status()
                result = response.json()
                st.markdown(result["answer"])
                with st.expander("Retrieved sources"):
                    for source in result.get("sources", []):
                        st.write(f"- {source['title']} (score: {source['score']})")
                st.session_state.messages.append({"role":"assistant","content":result["answer"],"sources":result.get("sources",[])})
            except requests.RequestException as exc:
                error = f"API unavailable at {API_URL}. Check that the API service is running. Details: {exc}"
                st.error(error)
                st.session_state.messages.append({"role":"assistant","content":error})
