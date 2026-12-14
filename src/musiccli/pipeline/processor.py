"""Класс MusicPipeline (Задание 4)"""

from typing import Iterable, Iterator, List

from musiccli.factories.transformers import Track, TrackFilter


class MusicPipeline:
    """Конвейер: последовательно применяет фильтры с логированием."""

    def __init__(self, filters: Iterable[TrackFilter]) -> None:
        """Создаёт конвейер из списка фильтров."""
        self._filters = list(filters)

    def process(self, tracks: List[Track]) -> List[Track]:
        """Применяет все фильтры по порядку, печатая промежуточные результаты."""
        current = tracks
        for i, f in enumerate(self._filters, 1):
            current = f(current)
            titles = [t["title"] for t in current]
            print(f"Шаг {i}: {f.__name__} -> {len(current)} треков: {titles}")
        return current

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self) -> Iterator[TrackFilter]:
        """Итерация по самим фильтрам."""
        return iter(self._filters)
