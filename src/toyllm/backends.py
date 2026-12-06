import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol


class ChatBackend(Protocol):
    """Streams an assistant response for one prompt."""

    def stream(self, prompt: str) -> Iterator[str]:
        """Yield response text in displayable chunks."""


@dataclass(frozen=True)
class EchoBackend:
    """Streams slices of the prompt without changing its content."""

    chunk_size: int = 3
    chunk_delay_seconds: float = 0

    def __post_init__(self) -> None:
        if self.chunk_size < 1:
            raise ValueError("chunk_size must be at least 1")
        if self.chunk_delay_seconds < 0:
            raise ValueError("chunk_delay_seconds cannot be negative")

    def stream(self, prompt: str) -> Iterator[str]:
        for start in range(0, len(prompt), self.chunk_size):
            if self.chunk_delay_seconds:
                time.sleep(self.chunk_delay_seconds)
            yield prompt[start : start + self.chunk_size]
