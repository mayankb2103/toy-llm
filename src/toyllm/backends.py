from typing import Protocol


class ChatBackend(Protocol):
    """Produces an assistant response for one prompt."""

    def generate(self, prompt: str) -> str:
        """Generate a response for the supplied prompt."""


class EchoBackend:
    """Temporary backend that returns the prompt unchanged."""

    def generate(self, prompt: str) -> str:
        return prompt
