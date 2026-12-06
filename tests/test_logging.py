from io import StringIO

import pytest

from toyllm.backends import EchoBackend
from toyllm.chat import ChatService
from toyllm.logging_config import configure_logging


def test_debug_logging_describes_stream_progress() -> None:
    output = StringIO()
    configure_logging("DEBUG", stream=output)

    response = ChatService(EchoBackend(chunk_size=2)).reply("hello")

    assert response.content == "hello"
    logs = output.getvalue()
    assert "logging.configured level=DEBUG" in logs
    assert "stream.started prompt_chars=5" in logs
    assert "stream.chunk index=3 chunk_chars=1 total_chars=5" in logs
    assert "stream.completed chunks=3 response_chars=5" in logs


def test_warning_mode_suppresses_debug_logs() -> None:
    output = StringIO()
    configure_logging("WARNING", stream=output)

    ChatService(EchoBackend()).reply("hello")

    assert output.getvalue() == ""


def test_unknown_log_level_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown log level: VERBOSE"):
        configure_logging("VERBOSE")
