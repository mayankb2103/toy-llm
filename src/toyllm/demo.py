import os

from toyllm.backends import EchoBackend
from toyllm.chat import ChatService

CHUNK_SIZE_ENV = "TOYLLM_ECHO_CHUNK_SIZE"
CHUNK_DELAY_ENV = "TOYLLM_ECHO_CHUNK_DELAY_SECONDS"
DEFAULT_CHUNK_SIZE = 3
DEFAULT_CHUNK_DELAY_SECONDS = 0.04


def get_demo_chunk_size() -> int:
    return int(os.getenv(CHUNK_SIZE_ENV, str(DEFAULT_CHUNK_SIZE)))


def get_demo_chunk_delay_seconds() -> float:
    return float(os.getenv(CHUNK_DELAY_ENV, str(DEFAULT_CHUNK_DELAY_SECONDS)))


def create_demo_chat_service() -> ChatService:
    return ChatService(
        EchoBackend(
            chunk_size=get_demo_chunk_size(),
            chunk_delay_seconds=get_demo_chunk_delay_seconds(),
        )
    )
