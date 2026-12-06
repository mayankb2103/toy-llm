import pytest

from toyllm.chat import ChatService


@pytest.mark.parametrize(
    "prompt",
    [
        "hello",
        "Explain KV caching",
        "Unicode works: नमस्ते 👋",
        "  preserve surrounding whitespace  ",
        "",
    ],
)
def test_echo_backend_returns_prompt_unchanged(prompt: str) -> None:
    assert ChatService().reply(prompt).content == prompt
