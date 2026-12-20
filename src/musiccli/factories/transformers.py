"""Фабрики фильтров треков на замыканиях (Задание 1)"""

from typing import Any, Callable, Dict, Iterable, List

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]


def create_genre_filter(genre: str) -> TrackFilter:
    """Оставляет только треки заданного жанра."""
    def genre_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if t["genre"] == genre]
    genre_filter.name = f"genre_filter({genre})"
    genre_filter.__name__ = f"genre_filter({genre})"
    return genre_filter


def create_duration_filter(max_seconds: int) -> TrackFilter:
    """Оставляет только треки длительностью не более max_seconds секунд."""
    def duration_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if t["duration"] <= max_seconds]
    duration_filter.name = f"duration_filter(<={max_seconds}s)"
    duration_filter.__name__ = f"duration_filter(<={max_seconds}s)"
    return duration_filter


def create_bpm_filter(min_bpm: float, max_bpm: float) -> TrackFilter:
    """Оставляет только треки с BPM в диапазоне [min_bpm, max_bpm]."""
    def bpm_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if min_bpm <= t["bpm"] <= max_bpm]
    bpm_filter.name = f"bpm_filter({min_bpm}-{max_bpm})"
    bpm_filter.__name__ = f"bpm_filter({min_bpm}-{max_bpm})"
    return bpm_filter


def create_artist_filter(artist: str) -> TrackFilter:
    """Оставляет треки, в имени исполнителя которых есть подстрока artist (без учёта регистра)."""
    needle = artist.casefold()

    def artist_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if needle in t["artist"].casefold()]
    artist_filter.name = f"artist_filter({artist})"
    artist_filter.__name__ = f"artist_filter({artist})"
    return artist_filter


def create_pipeline(filters: Iterable[TrackFilter]) -> TrackFilter:
    """Применяет список фильтров последовательно (слева направо)."""
    filters = list(filters)

    def pipeline(tracks: List[Track]) -> List[Track]:
        result = tracks
        for f in filters:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline
