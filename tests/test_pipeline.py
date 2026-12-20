"""Тесты класса MusicPipeline (Задание 4 ЛР 8) на pytest."""

import logging

import pytest

from musiccli.factories import create_duration_filter, create_genre_filter
from musiccli.pipeline import MusicPipeline


@pytest.fixture
def filters():
    """Два реальных фильтра: pop и длительность до 200 секунд."""
    return [create_genre_filter("pop"), create_duration_filter(200)]


def test_process_applies_filters_and_returns_result(sample_tracks, filters):
    result = MusicPipeline(filters).process(sample_tracks)
    assert [t["title"] for t in result] == ["Династия", "Moby Dick"]


def test_process_keeps_filter_order(sample_tracks):
    def first_two(items: list) -> list:
        return items[:2]

    def reverse(items: list) -> list:
        return items[::-1]

    a = MusicPipeline([first_two, reverse]).process(sample_tracks)
    b = MusicPipeline([reverse, first_two]).process(sample_tracks)
    assert [t["title"] for t in a] == ["3s", "Династия"]
    assert [t["title"] for t in b] == ["XYZPDQBGS", "Moby Dick"]


def test_process_of_empty_data_returns_empty_list(filters):
    assert MusicPipeline(filters).process([]) == []


def test_process_without_filters_returns_tracks_unchanged(sample_tracks):
    assert MusicPipeline([]).process(sample_tracks) == sample_tracks


def test_process_logs_each_step_at_debug_level(sample_tracks, filters, caplog):
    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        MusicPipeline(filters).process(sample_tracks)

    assert [r.levelname for r in caplog.records] == ["DEBUG", "DEBUG"]
    assert "Шаг 1: genre_filter(pop) -> 3 треков" in caplog.messages[0]
    assert "Шаг 2: duration_filter(<=200s) -> 2 треков" in caplog.messages[1]


def test_process_log_preview_shortens_long_track_lists(sample_tracks, caplog):
    def keep_all(items: list) -> list:
        return items

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        MusicPipeline([keep_all]).process(sample_tracks)

    assert "и ещё 3" in caplog.messages[0]   # 8 треков: показаны 5, остальные — числом


@pytest.mark.parametrize("count", [0, 1, 2])
def test_len_returns_number_of_filters(filters, count):
    assert len(MusicPipeline(filters[:count])) == count


def test_iter_returns_filters_in_order(filters):
    items = list(MusicPipeline(filters))
    assert items[0] is filters[0]
    assert items[1] is filters[1]


def test_pipeline_does_not_change_source_list(sample_tracks, filters):
    MusicPipeline(filters).process(sample_tracks)
    assert len(sample_tracks) == 8
