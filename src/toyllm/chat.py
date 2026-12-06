from collections.abc import Iterator
from dataclasses import dataclass

from toyllm.backends import ChatBackend, EchoBackend


@dataclass(frozen=True)
class ChatReply:
    content: str


class ChatService:
    """Application boundary shared by every chat interface."""

    def __init__(self, backend: ChatBackend | None = None) -> None:
        self._backend = backend or EchoBackend()

    def stream_reply(self, prompt: str) -> Iterator[str]:
        yield from self._backend.stream(prompt)

    def reply(self, prompt: str) -> ChatReply:
        return ChatReply(content="".join(self.stream_reply(prompt)))
