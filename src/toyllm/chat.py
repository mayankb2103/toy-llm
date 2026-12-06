from dataclasses import dataclass

from toyllm.backends import ChatBackend, EchoBackend


@dataclass(frozen=True)
class ChatReply:
    content: str


class ChatService:
    """Application boundary shared by every chat interface."""

    def __init__(self, backend: ChatBackend | None = None) -> None:
        self._backend = backend or EchoBackend()

    def reply(self, prompt: str) -> ChatReply:
        return ChatReply(content=self._backend.generate(prompt))
