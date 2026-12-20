"""Настройка логирования проекта music-cli (ЛР 11, этап 1)."""

"""
print - просто выводит текст, всё одинаково важно
logging - делит сообщения на уровни: 
DEBUG, 
INFO (обычные события),
WARNING (предупреждения), ERROR (ошибки)
"""

import logging
from logging.handlers import RotatingFileHandler  # Лог ротируется: когда файл достигает 1 МБ,
# создаётся резервная копия, всего хранится 3 старых файла.
# Это предотвращает разрастание лога на сервере
from pathlib import Path

LOGGER_NAME = "musiccli"
LOG_FORMAT = "[%(asctime)s] [%(levelname)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Ротация (бонус): файл не растёт бесконечно
MAX_LOG_BYTES = 1_000_000
BACKUP_COUNT = 3


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование в консоль и файл.

    setup_logging настраивает логгер так,
    чтобы сообщения писались одновременно в консоль и
    в файл data/app.log, с разными уровнями важности
    (DEBUG с флагом -v, INFO без него) и
    единым форматом [время][уровень] сообщение."""
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    #Повторный вызов не должен дублировать обработчики (и строки в логе)
    #Проходит по всем уже существующим обработчикам логгера, удаляет их и закрывает.
    for old_handler in list(logger.handlers):
        logger.removeHandler(old_handler)
        old_handler.close()

    # Уровень для консоли
    console_level = logging.DEBUG if verbose else logging.INFO
    #Создаёт объект, который форматирует каждую запись лога #
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    #Обработчик для консоли (stderr, чтобы не мешать выводу результата в stdout)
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
