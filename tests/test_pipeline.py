"""Тесты класса MusicPipeline (Задание 4 ЛР 8)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import logging  # noqa: E402
import unittest  # noqa: E402

from musiccli.factories import (  # noqa: E402
    create_duration_filter,
    create_genre_filter,
)
from musiccli.pipeline import MusicPipeline  # noqa: E402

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


def run_quietly(pipeline: MusicPipeline, tracks: list) -> tuple:
    """Запускает process, возвращает (результат, текст DEBUG-сообщений лога)."""
    with unittest.TestCase().assertLogs("musiccli", level="DEBUG") as captured:
        result = pipeline.process(tracks)
        # assertLogs требует хотя бы одну запись; для пустого конвейера добавим служебную
        logging.getLogger("musiccli").debug("конец")
    return result, "\n".join(r.getMessage() for r in captured.records)


class TestMusicPipeline(unittest.TestCase):
    """Проверка класса MusicPipeline."""

    def setUp(self) -> None:
        self.pop = create_genre_filter("pop")
        self.short = create_duration_filter(200)

    def test_process_result(self) -> None:
        result, _ = run_quietly(MusicPipeline([self.pop, self.short]), TRACKS)
        self.assertEqual([t["title"] for t in result], ["Династия", "Moby Dick"])

    def test_process_logs_each_step(self) -> None:
        _, output = run_quietly(MusicPipeline([self.pop, self.short]), TRACKS)
        self.assertIn("Шаг 1: genre_filter(pop) -> 3 треков", output)
        self.assertIn("Шаг 2: duration_filter(<=200s) -> 2 треков", output)

    def test_process_keeps_order(self) -> None:
        def first_two(items: list) -> list:
            return items[:2]

        def reverse(items: list) -> list:
            return items[::-1]

        result_a, _ = run_quietly(MusicPipeline([first_two, reverse]), TRACKS)
        result_b, _ = run_quietly(MusicPipeline([reverse, first_two]), TRACKS)
        self.assertEqual([t["title"] for t in result_a], ["3s", "Династия"])
        self.assertEqual([t["title"] for t in result_b], ["XYZPDQBGS", "Moby Dick"])

    def test_process_steps_are_debug_level(self) -> None:
        with self.assertLogs("musiccli", level="DEBUG") as captured:
            MusicPipeline([self.pop]).process(TRACKS)
        self.assertEqual([r.levelname for r in captured.records], ["DEBUG"])

    def test_process_empty_data(self) -> None:
        result, _ = run_quietly(MusicPipeline([self.pop]), [])
        self.assertEqual(result, [])

    def test_len(self) -> None:
        self.assertEqual(len(MusicPipeline([self.pop, self.short])), 2)
        self.assertEqual(len(MusicPipeline([])), 0)

    def test_iter_returns_filters(self) -> None:
        items = list(MusicPipeline([self.pop, self.short]))
        self.assertIs(items[0], self.pop)
        self.assertIs(items[1], self.short)


if __name__ == "__main__":
    unittest.main()
