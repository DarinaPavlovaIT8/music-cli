"""Класс MusicPipeline (Задание 4)"""

import logging
from typing import Iterable, Iterator, List

from musiccli.factories.transformers import Track, TrackFilter

logger = logging.getLogger(__name__)

PREVIEW_TITLES = 5


def _preview(tracks: List[Track]) -> str:
    """Короткий список названий: первые PREVIEW_TITLES и количество остальных."""
    titles = [t["title"] for t in tracks[:PREVIEW_TITLES]]
    rest = len(tracks) - len(titles)
    return f"{titles} и ещё {rest}" if rest > 0 else str(titles)


class MusicPipeline:
    """Конвейер: последовательно применяет фильтры с логированием."""

    def __init__(self, filters: Iterable[TrackFilter]) -> None:
        """Создаёт конвейер из списка фильтров."""
        self._filters = list(filters)

    def process(self, tracks: List[Track]) -> List[Track]:
        """Применяет все фильтры по порядку, логируя (DEBUG) каждый шаг."""
        current = tracks
        for i, f in enumerate(self._filters, 1):
            current = f(current)
            logger.debug(
                "Шаг %d: %s -> %d треков: %s",
                i, f.__name__, len(current), _preview(current),
            )
        return current

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self) -> Iterator[TrackFilter]:
        """Итерация по самим фильтрам."""
        return iter(self._filters)
