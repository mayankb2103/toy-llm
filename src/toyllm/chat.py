import logging
from collections.abc import Iterator
from dataclasses import dataclass

from toyllm.backends import ChatBackend, EchoBackend

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ChatReply:
    content: str


class ChatService:
    """Application boundary shared by every chat interface."""

    def __init__(self, backend: ChatBackend | None = None) -> None:
        self._backend = backend or EchoBackend()

    def stream_reply(self, prompt: str) -> Iterator[str]:
        logger.debug("stream.started prompt_chars=%d", len(prompt))
        streamed_chars = 0
        chunk_count = 0

        for chunk_count, chunk in enumerate(self._backend.stream(prompt), start=1):
            streamed_chars += len(chunk)
            logger.debug(
                "stream.chunk index=%d chunk_chars=%d total_chars=%d",
                chunk_count,
                len(chunk),
                streamed_chars,
            )
            yield chunk

        logger.debug(
            "stream.completed chunks=%d response_chars=%d",
            chunk_count,
            streamed_chars,
        )

    def reply(self, prompt: str) -> ChatReply:
        return ChatReply(content="".join(self.stream_reply(prompt)))
