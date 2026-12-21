"""Тесты класса Playlist (Задание 3 ЛР 8) на pytest."""

import pytest

from musiccli.analyzers import Playlist
from musiccli.factories import create_bpm_filter, create_genre_filter


@pytest.fixture
def playlist(sample_tracks):
    """Плейлист из 8 тестовых треков."""
    return Playlist(sample_tracks)


@pytest.mark.parametrize("count", [0, 8])
def test_len_returns_number_of_tracks(sample_tracks, count):
    assert len(Playlist(sample_tracks[:count])) == count


def test_call_applies_filter_to_tracks(playlist):
    playlist(create_genre_filter("pop"))
    assert len(playlist) == 3


def test_str_is_readable_and_not_memory_address(playlist):
    text = str(playlist)
    assert "Playlist (8 треков)" in text
    assert "Династия" in text
    assert "object at 0x" not in text


def test_history_lists_names_of_applied_filters(playlist):
    playlist(create_genre_filter("rock"))(create_bpm_filter(135, 200))
    assert playlist.history() == ["genre_filter(rock)", "bpm_filter(135-200)"]
