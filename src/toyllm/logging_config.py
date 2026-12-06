import logging
import os
from pathlib import Path
from typing import TextIO

LOGGER_NAMESPACE = "toyllm"
DEFAULT_LOG_LEVEL = "DEBUG"
LOG_LEVEL_ENV = "TOYLLM_LOG_LEVEL"
LOG_FILE_ENV = "TOYLLM_LOG_FILE"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def _resolve_level(level_name: str | None) -> tuple[str, int]:
    configured_level = (
        level_name or os.getenv(LOG_LEVEL_ENV, DEFAULT_LOG_LEVEL)
    ).upper()
    level = logging.getLevelNamesMapping().get(configured_level)
    if not isinstance(level, int):
        raise ValueError(f"Unknown log level: {configured_level}")
    return configured_level, level


def _configure_handler(
    handler: logging.Handler,
    level_name: str | None,
) -> logging.Logger:
    _, level = _resolve_level(level_name)

    logger = logging.getLogger(LOGGER_NAMESPACE)
    logger.handlers.clear()
    logger.setLevel(level)
    logger.propagate = False

    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logger.addHandler(handler)

    return logger


def configure_logging(
    level_name: str | None = None,
    stream: TextIO | None = None,
) -> logging.Logger:
    return _configure_handler(logging.StreamHandler(stream), level_name)


def configure_file_logging(
    level_name: str | None = None,
    path: str | Path | None = None,
) -> tuple[logging.Logger, Path]:
    configured_path = Path(
        path
        or os.getenv(
            LOG_FILE_ENV,
            Path.home() / ".local" / "state" / "toyllm" / "cli.log",
        )
    ).expanduser()
    configured_path.parent.mkdir(parents=True, exist_ok=True)

    handler = logging.FileHandler(configured_path, encoding="utf-8")
    return _configure_handler(handler, level_name), configured_path
