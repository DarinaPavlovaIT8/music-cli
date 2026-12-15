"""Автотесты исправленного «багнутого» скрипта Closure_5 (бонус Б4 ЛР 11).

Каждый тест проверяет, что соответствующий баг действительно исправлен.
"""

import importlib.util
import unittest
from pathlib import Path

_PATH = Path(__file__).resolve().parent.parent / "debug" / "closure_5_fixed.py"
_spec = importlib.util.spec_from_file_location("closure_5_fixed", _PATH)
fixed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fixed)

TRACKS = [
    {"title": "Песня ветра", "genre": "rock", "duration": 180, "bpm": 120},
    {"title": "Ночной город", "genre": "pop", "duration": 210, "bpm": 100},
    {"title": "Осенний блюз", "genre": "rock", "duration": 240, "bpm": 80},
    {"title": "Танцуй со мной", "genre": "pop", "duration": 190, "bpm": 128},
    {"title": "Рассвет", "genre": "ambient", "duration": 300, "bpm": 60},
]


def titles(tracks: list) -> list:
    return [t["title"] for t in tracks]


class TestFixedClosure5(unittest.TestCase):
    def test_bug1_genre_filter_keeps_only_given_genre(self) -> None:
        result = fixed.create_genre_filter("rock")(TRACKS)
        self.assertEqual(titles(result), ["Песня ветра", "Осенний блюз"])

    def test_bug2_duration_filter_uses_duration_key(self) -> None:
        result = fixed.create_duration_filter(200)(TRACKS)
        self.assertEqual(titles(result), ["Песня ветра", "Танцуй со мной"])

    def test_bug3_bpm_filter_includes_boundaries(self) -> None:
        result = fixed.create_bpm_filter(60, 128)(TRACKS)
        self.assertEqual(len(result), 5)  # 60 и 128 входят в диапазон
        self.assertEqual(len(fixed.create_bpm_filter(80, 120)(TRACKS)), 3)

    def test_bug4_pipeline_applies_all_filters(self) -> None:
        pipeline = fixed.create_pipeline([
            fixed.create_genre_filter("rock"),
            fixed.create_duration_filter(200),
            fixed.create_bpm_filter(80, 120),
        ])
        self.assertEqual(titles(pipeline(TRACKS)), ["Песня ветра"])

    def test_bug5_playlists_do_not_share_history(self) -> None:
        first = fixed.Playlist(TRACKS)
        second = fixed.Playlist(TRACKS)
        first(fixed.create_genre_filter("rock"))
        self.assertEqual(len(first.history()), 1)
        self.assertEqual(second.history(), [])

    def test_bug6_len_is_number_of_tracks(self) -> None:
        self.assertEqual(len(fixed.Playlist(TRACKS)), 5)
        self.assertEqual(len(fixed.Playlist([])), 0)

    def test_bug7_process_returns_tracks_not_titles(self) -> None:
        pipeline = fixed.MusicPipeline([fixed.create_genre_filter("pop")])
        result = pipeline.process(TRACKS)
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], dict)


if __name__ == "__main__":
    unittest.main()
