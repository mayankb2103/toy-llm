import sys
from pathlib import Path

import streamlit as st

from toyllm.chat import ChatService


@st.cache_resource
def get_chat_service() -> ChatService:
    return ChatService()


def render_app() -> None:
    st.set_page_config(page_title="ToyLLM", page_icon="💬")
    st.title("ToyLLM")
    st.caption(
        "The current backend is intentionally simple: it returns your prompt unchanged."
    )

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

    reply = get_chat_service().reply(prompt)
    st.session_state.messages.append({"role": "assistant", "content": reply.content})
    with st.chat_message("assistant"):
        st.markdown(reply.content)


def main() -> None:
    app_path = Path(__file__).resolve()
    sys.argv = ["streamlit", "run", str(app_path), "--server.headless=true"]

    from streamlit.web import cli as streamlit_cli

    raise SystemExit(streamlit_cli.main())


if __name__ == "__main__":
    render_app()
