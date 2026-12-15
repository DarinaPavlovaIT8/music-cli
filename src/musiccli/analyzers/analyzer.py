"""Класс Playlist (Задание 3 ЛР 8) и сводная статистика для режима stats."""

import logging
from typing import Dict, List

from musiccli.factories.transformers import Track, TrackFilter

logger = logging.getLogger(__name__)


class Playlist:
    """Плейлист: хранит треки и применяет к ним фильтры."""

    def __init__(self, tracks: List[Track]) -> None:
        """Создаёт плейлист из списка треков."""
        self._tracks = list(tracks)
        self._history: List[str] = []

    def __call__(self, filter_func: TrackFilter) -> "Playlist":
        """Применяет фильтр к трекам и записывает его имя в историю."""
        before = len(self._tracks)
        self._tracks = filter_func(self._tracks)
        self._history.append(filter_func.__name__)
        logger.debug(
            "Плейлист: %s, %d -> %d треков",
            filter_func.__name__, before, len(self._tracks),
        )
        return self

    def __len__(self) -> int:
        """Возвращает количество треков."""
        return len(self._tracks)

    def __str__(self) -> str:
        """Возвращает читаемое представление плейлиста."""
        # Выводим ВСЕ треки без сокращений
        lines = [
            f"  {i}. {t['title']} — {t['artist']} "
            f"[{t['genre']}, {t['duration']} с, {t['bpm']} BPM]"
            for i, t in enumerate(self._tracks, 1)
        ]
        body = "\n".join(lines) if lines else "  (пусто)"
        return f"Playlist ({len(self._tracks)} треков):\n{body}"

    def history(self) -> List[str]:
        """Возвращает список имён применённых фильтров."""
        return list(self._history)


def compute_stats(playlist: Playlist) -> Dict[str, str]:
    """Считает сводную статистику по трекам плейлиста."""
    tracks = playlist._tracks
    if not tracks:
        return {
            "Количество треков": "0",
            "Диапазон длительности": "нет данных",
            "Диапазон BPM": "нет данных",
            "Уникальные жанры": "нет данных",
            "Суммарная длительность": "0 с",
        }
    durations = [t["duration"] for t in tracks]
    bpms = [t["bpm"] for t in tracks]
    genres = sorted({t["genre"] for t in tracks})
    return {
        "Количество треков": str(len(playlist)),
        "Диапазон длительности": f"{min(durations)}-{max(durations)} с",
        "Диапазон BPM": f"{min(bpms)}-{max(bpms)}",
        "Уникальные жанры": ", ".join(genres),
        "Суммарная длительность": f"{sum(durations)} с",
    }
