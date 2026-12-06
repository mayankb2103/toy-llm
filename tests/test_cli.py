from collections.abc import Iterator

from toyllm.cli import run_chat


def test_cli_echoes_messages_until_exit() -> None:
    prompts: Iterator[str] = iter(["hello", "second message", "/exit"])
    output: list[str] = []

    run_chat(read=lambda _: next(prompts), write=output.append)

    assert output == [
        "ToyLLM echo chat. Enter /exit or /quit to stop.",
        "assistant> hello",
        "assistant> second message",
    ]
