"""Тесты фабрик фильтров (Задание 1 ЛР 8)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import unittest  # noqa: E402

from musiccli.factories import (  # noqa: E402
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)

_RAW = [
    ("Династия", "madk1d", "pop", 190, 120),
    ("3s", "Mindless Self Indulgence", "rock", 310, 140),
    ("Борода", "Птицу Емъ", "jazz", 150, 80),
    ("Живая вода", "Хаски", "pop", 210, 128),
    ("Rape Me", "Nirvana", "rock", 240, 150),
    ("Delirium", "Gorillaz", "jazz", 280, 95),
    ("Moby Dick", "Led Zeppelin", "pop", 180, 124),
    ("XYZPDQBGS", "The Left Rights", "rock", 200, 130),
]
_KEYS = ("title", "artist", "genre", "duration", "bpm")
TRACKS = [dict(zip(_KEYS, row)) for row in _RAW]


def titles(tracks: list) -> list:
    """Возвращает названия треков."""
    return [t["title"] for t in tracks]


class TestFactories(unittest.TestCase):
    """Проверка фабрик-замыканий."""

    def test_genre_filter(self) -> None:
        result = create_genre_filter("pop")(TRACKS)
        self.assertEqual(titles(result), ["Династия", "Живая вода", "Moby Dick"])

    def test_genre_filters_are_independent(self) -> None:
        pop = create_genre_filter("pop")
        rock = create_genre_filter("rock")
        self.assertEqual(titles(pop(TRACKS)), ["Династия", "Живая вода", "Moby Dick"])
        self.assertEqual(titles(rock(TRACKS)), ["3s", "Rape Me", "XYZPDQBGS"])

    def test_duration_filter_includes_boundary(self) -> None:
        result = create_duration_filter(200)(TRACKS)
        self.assertEqual(
            titles(result), ["Династия", "Борода", "Moby Dick", "XYZPDQBGS"]
        )

    def test_bpm_filter_range(self) -> None:
        result = create_bpm_filter(100, 135)(TRACKS)
        self.assertEqual(
            titles(result), ["Династия", "Живая вода", "Moby Dick", "XYZPDQBGS"]
        )

    def test_empty_input(self) -> None:
        self.assertEqual(create_genre_filter("pop")([]), [])
        self.assertEqual(create_duration_filter(100)([]), [])
        self.assertEqual(create_bpm_filter(0, 200)([]), [])

    def test_filter_name(self) -> None:
        self.assertEqual(create_genre_filter("pop").__name__, "genre_filter(pop)")
        self.assertEqual(
            create_duration_filter(200).__name__, "duration_filter(<=200s)"
        )

    def test_pipeline_combines_filters(self) -> None:
        pipeline = create_pipeline(
            [create_genre_filter("pop"), create_duration_filter(200)]
        )
        self.assertEqual(titles(pipeline(TRACKS)), ["Династия", "Moby Dick"])

    def test_pipeline_applies_left_to_right(self) -> None:
        def first(items: list) -> list:
            return items + [1]

        def second(items: list) -> list:
            return [i * 2 for i in items]

        self.assertEqual(create_pipeline([first, second])([]), [2])
        self.assertEqual(create_pipeline([second, first])([]), [1])


if __name__ == "__main__":
    unittest.main()
