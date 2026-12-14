"""Тесты класса Playlist (Задание 3 ЛР 8)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import unittest  # noqa: E402

from musiccli.analyzers import Playlist, compute_stats  # noqa: E402
from musiccli.factories import (  # noqa: E402
    create_bpm_filter,
    create_genre_filter,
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


class TestPlaylist(unittest.TestCase):
    """Проверка класса Playlist."""

    def test_call_applies_filter_and_updates_history(self) -> None:
        playlist = Playlist(TRACKS)
        playlist(create_genre_filter("pop"))
        self.assertEqual(len(playlist), 3)
        self.assertEqual(playlist.history(), ["genre_filter(pop)"])

    def test_call_returns_self_and_chains(self) -> None:
        playlist = Playlist(TRACKS)
        playlist(create_genre_filter("rock"))(create_bpm_filter(135, 200))
        self.assertEqual(len(playlist), 2)
        self.assertEqual(
            playlist.history(), ["genre_filter(rock)", "bpm_filter(135-200)"]
        )

    def test_source_list_is_not_changed(self) -> None:
        playlist = Playlist(TRACKS)
        playlist(create_genre_filter("jazz"))
        self.assertEqual(len(TRACKS), 8)

    def test_len(self) -> None:
        self.assertEqual(len(Playlist(TRACKS)), 8)
        self.assertEqual(len(Playlist([])), 0)

    def test_str_is_readable(self) -> None:
        text = str(Playlist(TRACKS))
        self.assertIn("Playlist (8 треков)", text)
        self.assertIn("Династия", text)
        self.assertNotIn("object at 0x", text)

    def test_str_empty(self) -> None:
        self.assertIn("(пусто)", str(Playlist([])))

    def test_history_returns_copy(self) -> None:
        playlist = Playlist(TRACKS)
        snapshot = playlist.history()
        snapshot.append("лишнее")
        self.assertEqual(playlist.history(), [])

    def test_compute_stats(self) -> None:
        stats = compute_stats(Playlist(TRACKS))
        self.assertEqual(stats["Количество треков"], "8")
        self.assertEqual(stats["Диапазон длительности"], "150-310 с")
        self.assertEqual(stats["Диапазон BPM"], "80-150")
        self.assertEqual(stats["Уникальные жанры"], "jazz, pop, rock")
        self.assertEqual(stats["Суммарная длительность"], "1760 с")

    def test_compute_stats_empty(self) -> None:
        stats = compute_stats(Playlist([]))
        self.assertEqual(stats["Количество треков"], "0")
        self.assertEqual(stats["Диапазон BPM"], "нет данных")


if __name__ == "__main__":
    unittest.main()
