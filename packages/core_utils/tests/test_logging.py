"""Tests for core_utils.logging."""

import logging

from core_utils.logging import get_logger


def test_get_logger_returns_logger() -> None:
    logger = get_logger("test.logger")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test.logger"


def test_get_logger_idempotent() -> None:
    a = get_logger("idempotent")
    b = get_logger("idempotent")
    assert a is b
