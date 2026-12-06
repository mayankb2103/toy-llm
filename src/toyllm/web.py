import sys
from pathlib import Path

import streamlit as st

from toyllm.chat import ChatService
from toyllm.demo import create_demo_chat_service


@st.cache_resource
def get_chat_service() -> ChatService:
    return create_demo_chat_service()


def render_app() -> None:
    st.set_page_config(page_title="ToyLLM", page_icon="💬")
    st.title("ToyLLM")
    st.caption("The echo backend streams your prompt back in simulated chunks.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Send a message")
    if prompt is None:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = st.write_stream(get_chat_service().stream_reply(prompt))
    st.session_state.messages.append({"role": "assistant", "content": response})


def main() -> None:
    app_path = Path(__file__).resolve()
    sys.argv = ["streamlit", "run", str(app_path), "--server.headless=true"]

    from streamlit.web import cli as streamlit_cli

    raise SystemExit(streamlit_cli.main())


if __name__ == "__main__":
    render_app()
