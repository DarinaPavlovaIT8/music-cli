"""Общие фикстуры и настройка для всех тестов (ЛР 12).

Файл conftest.py pytest подхватывает автоматически: фикстуры отсюда доступны
во всех тестовых модулях без импорта.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Dict, List

import pytest

ROOT = Path(__file__).resolve().parent.parent
for _path in (ROOT / "src", ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

_KEYS = ("title", "artist", "genre", "duration", "bpm")
_RAW = [
    ("Династия", "madk1d", "pop", 190, 120),
    ("3s", "Mindless Self Indulgence", "rock", 310, 140),
    ("Борода", "Птицу Емъ", "jazz", 150, 80),
    ("Живая вода", "Хаски", "pop", 210, 128),
    ("Rape Me", "Nirvana", "rock", 240, 150),
    ("Delirium", "Gorillaz", "jazz", 280, 95),
    ("Moby Dick", "Led Zeppelin", "pop", 180, 124),
    ("XYZPDQBGS", "The Left Rights", "rock", 200, 130),
]


@pytest.fixture
def sample_tracks() -> List[Dict]:
    """Свежий список из 8 треков для каждого теста (изменения не «протекают»)."""
    return [dict(zip(_KEYS, row)) for row in _RAW]


@pytest.fixture
def input_file(tmp_path: Path, sample_tracks: List[Dict]) -> Path:
    """Временный input.json с 8 треками."""
    path = tmp_path / "input.json"
    path.write_text(json.dumps(sample_tracks, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture(autouse=True)
def isolated_musiccli_logger():
    """Возвращает логгер 'musiccli' в исходное состояние после каждого теста.

    setup_logging() навешивает обработчики и выключает propagate; без очистки
    это влияло бы на соседние тесты (нарушало бы их независимость).
    """
    logger = logging.getLogger("musiccli")
    saved = (logger.level, logger.propagate, list(logger.handlers))
    yield
    for handler in list(logger.handlers):
        if handler not in saved[2]:
            logger.removeHandler(handler)
            handler.close()
    logger.setLevel(saved[0])
    logger.propagate = saved[1]
