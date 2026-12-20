"""Тесты фабрик фильтров (Задание 1 ЛР 8) на pytest: фикстуры + параметризация."""

import pytest

from musiccli.factories import (
    create_artist_filter,
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)


def titles(tracks: list) -> list:
    """Возвращает названия треков."""
    return [t["title"] for t in tracks]


@pytest.fixture
def pop_filter():
    """Готовый фильтр по жанру pop."""
    return create_genre_filter("pop")


# ---------- базовая функциональность (параметризовано, Б6: ≥ 3 набора) ----------

@pytest.mark.parametrize("genre, expected", [
    ("pop", ["Династия", "Живая вода", "Moby Dick"]),
    ("rock", ["3s", "Rape Me", "XYZPDQBGS"]),
    ("jazz", ["Борода", "Delirium"]),
    ("metal", []),
])
def test_genre_filter_keeps_only_requested_genre(sample_tracks, genre, expected):
    assert titles(create_genre_filter(genre)(sample_tracks)) == expected


@pytest.mark.parametrize("max_seconds, expected_count", [
    (150, 1),
    (200, 4),
    (1000, 8),
    (100, 0),
])
def test_duration_filter_keeps_tracks_not_longer_than_limit(
    sample_tracks, max_seconds, expected_count
):
    assert len(create_duration_filter(max_seconds)(sample_tracks)) == expected_count


@pytest.mark.parametrize("low, high, expected_count", [
    (100, 135, 4),
    (0, 1000, 8),
    (150, 150, 1),
    (200, 300, 0),
])
def test_bpm_filter_keeps_tracks_inside_range(sample_tracks, low, high, expected_count):
    assert len(create_bpm_filter(low, high)(sample_tracks)) == expected_count


# ---------- пустой вход ----------

@pytest.mark.parametrize("make_filter", [
    lambda: create_genre_filter("pop"),
    lambda: create_duration_filter(100),
    lambda: create_bpm_filter(0, 200),
    lambda: create_artist_filter("nirvana"),
    lambda: create_pipeline([]),
], ids=["genre", "duration", "bpm", "artist", "pipeline"])
def test_every_factory_returns_empty_list_for_empty_input(make_filter):
    assert make_filter()([]) == []


# ---------- граничные значения ----------

def test_duration_filter_includes_track_equal_to_limit(sample_tracks):
    result = create_duration_filter(200)(sample_tracks)
    assert "XYZPDQBGS" in titles(result)  # duration == 200


def test_bpm_filter_includes_both_range_boundaries(sample_tracks):
    result = create_bpm_filter(80, 150)(sample_tracks)
    assert "Борода" in titles(result)    # bpm == 80 (нижняя граница)
    assert "Rape Me" in titles(result)   # bpm == 150 (верхняя граница)


# ---------- независимость и чистота ----------

def test_filters_with_different_params_are_independent(sample_tracks):
    short = create_duration_filter(180)
    long_ = create_duration_filter(300)
    assert len(long_(sample_tracks)) == 7
    assert len(short(sample_tracks)) == 2   # параметр short не «испорчен» вызовом long_


def test_filter_does_not_mutate_source_list(sample_tracks, pop_filter):
    pop_filter(sample_tracks)
    assert len(sample_tracks) == 8


@pytest.mark.parametrize("factory_call, expected_name", [
    (lambda: create_genre_filter("pop"), "genre_filter(pop)"),
    (lambda: create_duration_filter(200), "duration_filter(<=200s)"),
    (lambda: create_bpm_filter(100, 135), "bpm_filter(100-135)"),
    (lambda: create_artist_filter("nirvana"), "artist_filter(nirvana)"),
])
def test_filter_name_describes_its_parameters(factory_call, expected_name):
    assert factory_call().__name__ == expected_name


# ---------- create_pipeline ----------

def test_pipeline_combines_real_filters(sample_tracks, pop_filter):
    pipeline = create_pipeline([pop_filter, create_duration_filter(200)])
    assert titles(pipeline(sample_tracks)) == ["Династия", "Moby Dick"]


def test_pipeline_applies_filters_left_to_right():
    def first(items: list) -> list:
        return items + [1]

    def second(items: list) -> list:
        return [i * 2 for i in items]

    assert create_pipeline([first, second])([]) == [2]
    assert create_pipeline([second, first])([]) == [1]


def test_empty_pipeline_returns_all_tracks(sample_tracks):
    assert len(create_pipeline([])(sample_tracks)) == 8


# ---------- TDD (бонус Б1): create_artist_filter написан после этих тестов ----------

@pytest.mark.parametrize("query, expected", [
    ("Nirvana", ["Rape Me"]),
    ("nirvana", ["Rape Me"]),     # регистр не важен
    ("led", ["Moby Dick"]),       # поиск по подстроке
    ("Queen", []),
])
def test_artist_filter_matches_substring_ignoring_case(sample_tracks, query, expected):
    assert titles(create_artist_filter(query)(sample_tracks)) == expected
