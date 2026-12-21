"""Тесты класса MusicPipeline (Задание 4 ЛР 8) на pytest."""

import pytest

from musiccli.factories import create_duration_filter, create_genre_filter
from musiccli.pipeline import MusicPipeline


@pytest.fixture
def filters():
    """Два реальных фильтра: pop и длительность до 200 секунд."""
    return [create_genre_filter("pop"), create_duration_filter(200)]


def test_process_applies_filters_sequentially(sample_tracks, filters):
    result = MusicPipeline(filters).process(sample_tracks)
    assert [t["title"] for t in result] == ["Династия", "Moby Dick"]


def test_len_returns_number_of_filters(filters):
    assert len(MusicPipeline(filters)) == 2


def test_iter_returns_filters_in_order(filters):
    items = list(MusicPipeline(filters))
    assert items[0] is filters[0]
    assert items[1] is filters[1]
