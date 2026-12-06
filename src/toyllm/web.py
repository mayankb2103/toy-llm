import argparse
import os
import sys
from pathlib import Path

import streamlit as st

from toyllm.chat import ChatService
from toyllm.demo import (
    CHUNK_DELAY_ENV,
    create_demo_chat_service,
    get_demo_chunk_delay_seconds,
)
from toyllm.logging_config import LOG_LEVEL_ENV, configure_logging


@st.cache_resource
def get_chat_service() -> ChatService:
    return create_demo_chat_service()


def render_app() -> None:
    configure_logging()
    st.set_page_config(page_title="ToyLLM", page_icon="💬")
    st.title("ToyLLM")
    st.caption(
        "The echo backend streams your prompt back in simulated chunks. "
        f"Log level: {os.getenv(LOG_LEVEL_ENV, 'DEBUG')}. "
        f"Artificial chunk delay: {get_demo_chunk_delay_seconds():.3f}s."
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

    with st.chat_message("assistant"):
        response = st.write_stream(get_chat_service().stream_reply(prompt))
    st.session_state.messages.append({"role": "assistant", "content": response})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the ToyLLM Streamlit app.")
    parser.add_argument("--address", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--log-level", default="DEBUG")
    parser.add_argument("--chunk-delay", type=float, default=0.04)
    args = parser.parse_args()

    os.environ[LOG_LEVEL_ENV] = args.log_level
    os.environ[CHUNK_DELAY_ENV] = str(args.chunk_delay)

    app_path = Path(__file__).resolve()
    sys.argv = [
        "streamlit",
        "run",
        str(app_path),
        "--server.headless=true",
        f"--server.address={args.address}",
        f"--server.port={args.port}",
    ]

    from streamlit.web import cli as streamlit_cli

    raise SystemExit(streamlit_cli.main())


if __name__ == "__main__":
    render_app()
