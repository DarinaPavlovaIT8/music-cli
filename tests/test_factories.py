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


# 1. Базовая функциональность
@pytest.mark.parametrize("genre, expected", [
    ("pop", ["Династия", "Живая вода", "Moby Dick"]),
    ("metal", []),
])
def test_genre_filter_keeps_only_requested_genre(sample_tracks, genre, expected):
    assert titles(create_genre_filter(genre)(sample_tracks)) == expected


# 2. Пустой вход
@pytest.mark.parametrize("make_filter", [
    lambda: create_genre_filter("pop"),
    lambda: create_bpm_filter(0, 200),
], ids=["genre", "bpm"])
def test_filter_returns_empty_list_for_empty_input(make_filter):
    assert make_filter()([]) == []


# 3. Граничное значение
@pytest.mark.parametrize("track_filter, expected_count", [
    (create_duration_filter(200), 4),    # duration == 200 проходит (<=)
    (create_bpm_filter(150, 150), 1),    # bpm == min == max проходит
])
def test_filter_includes_value_equal_to_boundary(sample_tracks, track_filter, expected_count):
    assert len(track_filter(sample_tracks)) == expected_count


# 4. Независимость фабрик
def test_filters_with_different_params_are_independent(sample_tracks):
    short = create_duration_filter(180)
    long_ = create_duration_filter(300)
    assert len(long_(sample_tracks)) == 7
    assert len(short(sample_tracks)) == 2   # параметр short не «испорчен» вызовом long_


# 5. Конвейер create_pipeline: порядок применения
def test_pipeline_applies_filters_left_to_right():
    def first(items: list) -> list:
        return items + [1]

    def second(items: list) -> list:
        return [i * 2 for i in items]

    assert create_pipeline([first, second])([]) == [2]
    assert create_pipeline([second, first])([]) == [1]


# Бонус Б1 (TDD): create_artist_filter написан ПОСЛЕ этого теста
@pytest.mark.parametrize("query, expected", [
    ("NIRVANA", ["Rape Me"]),   # регистр не важен
    ("led", ["Moby Dick"]),     # поиск по подстроке
])
def test_artist_filter_matches_substring_ignoring_case(sample_tracks, query, expected):
    assert titles(create_artist_filter(query)(sample_tracks)) == expected
