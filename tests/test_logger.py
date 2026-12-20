"""Тесты настройки логирования (ЛР 11, этап 1) — мигрированы на pytest (бонус Б2)."""

import logging
from logging.handlers import RotatingFileHandler

import pytest

from musiccli.logger import setup_logging


@pytest.fixture
def log_file(tmp_path):
    """Путь к логу во вложенной папке, которой ещё не существует."""
    return tmp_path / "nested" / "app.log"


def console_handler(logger: logging.Logger) -> logging.Handler:
    return next(h for h in logger.handlers if not isinstance(h, logging.FileHandler))


def test_creates_two_handlers_and_log_dir(log_file):
    logger = setup_logging(log_file)
    assert len(logger.handlers) == 2
    assert log_file.parent.exists()


@pytest.mark.parametrize("verbose, level", [(False, logging.INFO), (True, logging.DEBUG)])
def test_console_level_depends_on_verbose(log_file, verbose, level):
    logger = setup_logging(log_file, verbose=verbose)
    assert console_handler(logger).level == level


@pytest.mark.parametrize("level", ["DEBUG", "INFO", "WARNING", "ERROR"])
def test_file_receives_every_level(log_file, level):
    logger = setup_logging(log_file, verbose=False)
    logger.log(getattr(logging, level), "сообщение")
    assert f"[{level}]" in log_file.read_text(encoding="utf-8")


def test_log_line_has_expected_format(log_file):
    setup_logging(log_file).info("привет")
    line = log_file.read_text(encoding="utf-8").splitlines()[0]
    assert line.endswith("[INFO] привет")
    assert line.startswith("[20")


def test_file_is_appended_not_overwritten(log_file):
    setup_logging(log_file).info("первый запуск")
    setup_logging(log_file).info("второй запуск")
    text = log_file.read_text(encoding="utf-8")
    assert "первый запуск" in text and "второй запуск" in text


def test_repeated_setup_does_not_duplicate_handlers(log_file):
    setup_logging(log_file)
    logger = setup_logging(log_file)
    logger.info("одна строка")
    assert len(logger.handlers) == 2
    assert log_file.read_text(encoding="utf-8").count("одна строка") == 1


def test_file_handler_is_rotating_and_appends(log_file):
    logger = setup_logging(log_file)
    handler = next(h for h in logger.handlers if isinstance(h, RotatingFileHandler))
    assert handler.mode == "a"
    assert handler.maxBytes > 0


def test_child_logger_writes_to_same_file(log_file):
    setup_logging(log_file)
    logging.getLogger("musiccli.pipeline.processor").warning("из дочернего")
    assert "из дочернего" in log_file.read_text(encoding="utf-8")
