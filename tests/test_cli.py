from collections.abc import Iterator
from io import StringIO

from toyllm.backends import EchoBackend
from toyllm.chat import ChatService
from toyllm.cli import run_chat


def test_cli_echoes_messages_until_exit() -> None:
    prompts: Iterator[str] = iter(["hello", "second message", "/exit"])
    output = StringIO()
    service = ChatService(EchoBackend(chunk_size=2))

    run_chat(service=service, read=lambda _: next(prompts), output=output)

    assert output.getvalue() == (
        "ToyLLM streaming echo chat. Enter /exit or /quit to stop.\n"
        "assistant> hello\n"
        "assistant> second message\n"
    )
