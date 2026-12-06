import argparse
import os
import sys
from collections.abc import Callable
from typing import TextIO

from toyllm.chat import ChatService
from toyllm.demo import create_demo_chat_service
from toyllm.logging_config import LOG_LEVEL_ENV, configure_file_logging

EXIT_COMMANDS = frozenset({"/exit", "/quit"})


def run_chat(
    service: ChatService | None = None,
    read: Callable[[str], str] = input,
    output: TextIO | None = None,
) -> None:
    chat = service or ChatService()
    destination = output or sys.stdout
    destination.write("ToyLLM streaming echo chat. Enter /exit or /quit to stop.\n")
    destination.flush()

    while True:
        try:
            prompt = read("you> ")
        except (EOFError, KeyboardInterrupt):
            destination.write("\n")
            destination.flush()
            return

        if prompt.strip().lower() in EXIT_COMMANDS:
            return

        destination.write("assistant> ")
        for chunk in chat.stream_reply(prompt):
            destination.write(chunk)
            destination.flush()
        destination.write("\n")
        destination.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with ToyLLM.")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Write DEBUG diagnostics to the CLI log file.",
    )
    args = parser.parse_args()

    log_level = "DEBUG" if args.debug else os.getenv(LOG_LEVEL_ENV, "WARNING")
    configure_file_logging(log_level)
    run_chat(service=create_demo_chat_service())


if __name__ == "__main__":
    main()
