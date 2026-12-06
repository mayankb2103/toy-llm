import pytest

from toyllm.backends import EchoBackend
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


def test_echo_backend_streams_predictable_chunks() -> None:
    service = ChatService(EchoBackend(chunk_size=3))

    assert list(service.stream_reply("streaming")) == ["str", "eam", "ing"]


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("chunk_size", 0, "chunk_size must be at least 1"),
        ("chunk_delay_seconds", -0.1, "chunk_delay_seconds cannot be negative"),
    ],
)
def test_echo_backend_rejects_invalid_stream_configuration(
    field: str,
    value: int | float,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        EchoBackend(**{field: value})
