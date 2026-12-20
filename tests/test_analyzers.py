"""Тесты класса Playlist и compute_stats (Задание 3 ЛР 8) на pytest."""

import pytest

from musiccli.analyzers import Playlist, compute_stats
from musiccli.factories import create_bpm_filter, create_genre_filter


@pytest.fixture
def playlist(sample_tracks):
    """Плейлист из 8 тестовых треков."""
    return Playlist(sample_tracks)


@pytest.mark.parametrize("count", [0, 1, 5])
def test_len_returns_number_of_tracks(sample_tracks, count):
    assert len(Playlist(sample_tracks[:count])) == count


def test_call_applies_filter_to_tracks(playlist):
    playlist(create_genre_filter("pop"))
    assert len(playlist) == 3


def test_call_records_filter_name_in_history(playlist):
    playlist(create_genre_filter("pop"))
    assert playlist.history() == ["genre_filter(pop)"]


def test_call_returns_self_so_calls_can_be_chained(playlist):
    result = playlist(create_genre_filter("rock"))(create_bpm_filter(135, 200))
    assert result is playlist
    assert playlist.history() == ["genre_filter(rock)", "bpm_filter(135-200)"]
    assert len(playlist) == 2


def test_playlist_does_not_change_source_list(sample_tracks):
    Playlist(sample_tracks)(create_genre_filter("jazz"))
    assert len(sample_tracks) == 8


def test_history_returns_copy(playlist):
    snapshot = playlist.history()
    snapshot.append("лишнее")
    assert playlist.history() == []


def test_str_is_readable_and_not_memory_address(playlist):
    text = str(playlist)
    assert "Playlist (8 треков)" in text
    assert "Династия — madk1d [pop, 190 с, 120 BPM]" in text
    assert "object at 0x" not in text


def test_str_of_empty_playlist_says_it_is_empty():
    assert "(пусто)" in str(Playlist([]))


def test_compute_stats_returns_summary(playlist):
    stats = compute_stats(playlist)
    assert stats["Количество треков"] == "8"
    assert stats["Диапазон длительности"] == "150-310 с"
    assert stats["Диапазон BPM"] == "80-150"
    assert stats["Уникальные жанры"] == "jazz, pop, rock"
    assert stats["Суммарная длительность"] == "1760 с"


def test_compute_stats_for_empty_playlist():
    stats = compute_stats(Playlist([]))
    assert stats["Количество треков"] == "0"
    assert stats["Диапазон BPM"] == "нет данных"
    assert stats["Суммарная длительность"] == "0 с"


def test_compute_stats_for_single_track_has_equal_range_bounds(sample_tracks):
    stats = compute_stats(Playlist(sample_tracks[:1]))
    assert stats["Диапазон длительности"] == "190-190 с"
    assert stats["Уникальные жанры"] == "pop"
