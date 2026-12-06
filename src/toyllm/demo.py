from toyllm.backends import EchoBackend
from toyllm.chat import ChatService


def create_demo_chat_service() -> ChatService:
    return ChatService(
        EchoBackend(
            chunk_size=3,
            chunk_delay_seconds=0.04,
        )
    )
