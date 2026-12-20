"""Фабрики-замыкания для фильтрации треков (Задание 1 ЛР 8)."""

from musiccli.factories.transformers import (
    Track,
    TrackFilter,
    create_artist_filter,
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)

__all__ = [
    "Track",
    "TrackFilter",
    "create_genre_filter",
    "create_artist_filter",
    "create_duration_filter",
    "create_bpm_filter",
    "create_pipeline",
]
