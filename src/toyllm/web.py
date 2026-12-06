import argparse
import math
import os
import sys
import time
from pathlib import Path

import streamlit as st

from toyllm.chat import ChatService
from toyllm.demo import (
    CHUNK_DELAY_ENV,
    create_demo_chat_service,
    get_demo_chunk_delay_seconds,
    get_demo_chunk_size,
)
from toyllm.logging_config import LOG_LEVEL_ENV, configure_logging


@st.cache_resource
def get_chat_service() -> ChatService:
    return create_demo_chat_service()


def render_debug_details() -> None:
    details = st.session_state.get("last_debug_details")
    if details is None:
        return
    with st.expander("Debug details", expanded=True):
        st.json(details)


def render_app() -> None:
    st.set_page_config(page_title="ToyLLM", page_icon="💬")
    default_debug = os.getenv(LOG_LEVEL_ENV, "WARNING").upper() == "DEBUG"
    debug_enabled = st.sidebar.toggle("Debug mode", value=default_debug)
    log_level = "DEBUG" if debug_enabled else "WARNING"
    configure_logging(log_level)

    st.title("ToyLLM")
    st.caption(
        "The echo backend streams your prompt back in simulated chunks. "
        f"Log level: {log_level}. "
        f"Artificial chunk delay: {get_demo_chunk_delay_seconds():.3f}s."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Send a message")
    if prompt is None:
        if debug_enabled:
            render_debug_details()
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    started_at = time.perf_counter()
    with st.chat_message("assistant"):
        response = st.write_stream(get_chat_service().stream_reply(prompt))
    elapsed_ms = (time.perf_counter() - started_at) * 1000
    st.session_state.messages.append({"role": "assistant", "content": response})

    if debug_enabled:
        chunk_size = get_demo_chunk_size()
        chunk_count = math.ceil(len(response) / chunk_size) if response else 0
        st.session_state.last_debug_details = {
            "prompt_characters": len(prompt),
            "response_characters": len(response),
            "simulated_chunks": chunk_count,
            "chunk_size": chunk_size,
            "artificial_chunk_delay_seconds": get_demo_chunk_delay_seconds(),
            "elapsed_milliseconds": round(elapsed_ms, 2),
        }
        render_debug_details()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the ToyLLM Streamlit app.")
    parser.add_argument("--address", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--log-level", default="WARNING")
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
