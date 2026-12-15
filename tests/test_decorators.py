"""Тесты декораторов на функциях предметной области (Задание 2 ЛР 8)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import unittest  # noqa: E402

from musiccli.decorators import count_calls, log_calls, retry  # noqa: E402


# Тестовые данные — треки из плейлиста
TRACKS = [
    {"title": "Династия", "artist": "madk1d", "genre": "pop", "duration": 190, "bpm": 120},
    {"title": "3s", "artist": "Mindless Self Indulgence", "genre": "rock", "duration": 310, "bpm": 140},
    {"title": "Moby Dick", "artist": "Led Zeppelin", "genre": "pop", "duration": 180, "bpm": 124},
]


class TestLogCalls(unittest.TestCase):
    """Проверка @log_calls на функциях работы с треками."""

    def test_log_filter_calls(self) -> None:
        """Декоратор логирует вызов фильтра треков."""
        @log_calls
        def filter_by_genre(tracks, genre):
            return [t for t in tracks if t["genre"] == genre]

        with self.assertLogs("musiccli", level="DEBUG") as captured:
            result = filter_by_genre(TRACKS, "pop")

        self.assertEqual(len(result), 2)
        self.assertEqual(len(captured.records), 2)
        self.assertTrue(all(r.levelname == "DEBUG" for r in captured.records))
        first = captured.records[0].getMessage()
        self.assertIn("filter_by_genre", first)
        self.assertIn("pop", first)

    def test_log_preserves_metadata(self) -> None:
        """Декоратор сохраняет имя и документацию функции."""
        @log_calls
        def get_track_duration(track):
            """Возвращает длительность трека."""
            return track["duration"]

        self.assertEqual(get_track_duration.__name__, "get_track_duration")
        self.assertEqual(get_track_duration.__doc__, "Возвращает длительность трека.")


class TestCountCalls(unittest.TestCase):
    """Проверка @count_calls на функциях обработки плейлиста."""

    def test_count_filter_applications(self) -> None:
        """Счётчик увеличивается при каждом применении фильтра."""
        @count_calls
        def apply_genre_filter(tracks, genre):
            return [t for t in tracks if t["genre"] == genre]

        apply_genre_filter(TRACKS, "pop")
        apply_genre_filter(TRACKS, "rock")
        apply_genre_filter(TRACKS, "pop")

        self.assertEqual(apply_genre_filter.call_count, 3)

    def test_independent_counters(self) -> None:
        """У каждой декорированной функции свой счётчик."""
        @count_calls
        def filter_pop(tracks):
            return [t for t in tracks if t["genre"] == "pop"]

        @count_calls
        def filter_rock(tracks):
            return [t for t in tracks if t["genre"] == "rock"]

        filter_pop(TRACKS)
        filter_pop(TRACKS)
        filter_rock(TRACKS)

        self.assertEqual(filter_pop.call_count, 2)
        self.assertEqual(filter_rock.call_count, 1)


class TestRetry(unittest.TestCase):
    """Проверка @retry на имитации загрузки трека."""

    def test_retry_on_track_load(self) -> None:
        """Декоратор повторяет загрузку трека при сбое."""
        attempts = {"count": 0}

        @retry(times=3)
        def load_track(track_id):
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise ConnectionError(f"Не удалось загрузить трек {track_id}")
            return {"id": track_id, "title": "Загружен"}

        with self.assertLogs("musiccli", level="WARNING") as captured:
            result = load_track("track_123")
        self.assertEqual(result["title"], "Загружен")
        self.assertEqual(attempts["count"], 3)
        self.assertEqual(len(captured.records), 2)  # две неудачные попытки

    def test_retry_exhausted(self) -> None:
        """Декоратор пробрасывает ошибку после исчерпания попыток."""
        attempts = {"count": 0}

        @retry(times=2)
        def load_track(track_id):
            attempts["count"] += 1
            raise ConnectionError(f"Сбой загрузки {track_id}")

        with self.assertLogs("musiccli", level="WARNING"):
            with self.assertRaises(ConnectionError):
                load_track("track_456")
        self.assertEqual(attempts["count"], 2)


if __name__ == "__main__":
    unittest.main()