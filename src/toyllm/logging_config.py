import logging
import os
from typing import TextIO

LOGGER_NAMESPACE = "toyllm"
DEFAULT_LOG_LEVEL = "DEBUG"
LOG_LEVEL_ENV = "TOYLLM_LOG_LEVEL"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def configure_logging(
    level_name: str | None = None,
    stream: TextIO | None = None,
) -> logging.Logger:
    configured_level = (
        level_name or os.getenv(LOG_LEVEL_ENV, DEFAULT_LOG_LEVEL)
    ).upper()
    level = logging.getLevelNamesMapping().get(configured_level)
    if not isinstance(level, int):
        raise ValueError(f"Unknown log level: {configured_level}")

    logger = logging.getLogger(LOGGER_NAMESPACE)
    logger.handlers.clear()
    logger.setLevel(level)
    logger.propagate = False

    handler = logging.StreamHandler(stream)
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logger.addHandler(handler)

    logger.debug("logging.configured level=%s", configured_level)
    return logger
