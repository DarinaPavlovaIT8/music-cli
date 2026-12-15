"""Настройка логирования проекта music-cli (ЛР 11, этап 1)."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "musiccli"
LOG_FORMAT = "[%(asctime)s] [%(levelname)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Ротация (бонус Б2): файл не растёт бесконечно
MAX_LOG_BYTES = 1_000_000
BACKUP_COUNT = 3


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование в консоль и файл.

    Args:
        log_file: путь к файлу лога
        verbose: если True — в консоли уровень DEBUG, иначе INFO

    Returns:
        Настроенный логгер пакета ``musiccli``. Логгеры модулей
        (``musiccli.pipeline.processor`` и т.д.) наследуют его обработчики.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # Повторный вызов не должен дублировать обработчики (и строки в логе)
    for old_handler in list(logger.handlers):
        logger.removeHandler(old_handler)
        old_handler.close()

    # Уровень для консоли
    console_level = logging.DEBUG if verbose else logging.INFO

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # Обработчик для консоли (stderr, чтобы не мешать выводу результата в stdout)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)

    # Обработчик для файла: дозапись ("a") + ротация
    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        log_file,
        mode="a",
        maxBytes=MAX_LOG_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)  # В файл пишем всё
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
