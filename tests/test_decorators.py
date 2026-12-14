"""Тесты декораторов (Задание 2 ЛР 8)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import contextlib  # noqa: E402
import io  # noqa: E402
import unittest  # noqa: E402

from musiccli.decorators import count_calls, log_calls, retry  # noqa: E402


class TestLogCalls(unittest.TestCase):
    """Проверка @log_calls."""

    def test_output_and_result(self) -> None:
        @log_calls
        def add(a: int, b: int) -> int:
            """Складывает два числа."""
            return a + b

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            result = add(3, 5)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(result, 8)
        self.assertEqual(lines[0], "[LOG] Вызов 'add' с аргументами (3, 5)")
        self.assertEqual(lines[1], "[LOG] Результат: 8")

    def test_kwargs_and_strings(self) -> None:
        @log_calls
        def greet(name: str, times: int = 1) -> str:
            return f"Привет, {name}!"

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            greet("Мир", times=2)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(lines[0], "[LOG] Вызов 'greet' с аргументами ('Мир', times=2)")
        self.assertEqual(lines[1], "[LOG] Результат: 'Привет, Мир!'")

    def test_metadata_preserved(self) -> None:
        @log_calls
        def add(a: int, b: int) -> int:
            """Складывает два числа."""
            return a + b

        self.assertEqual(add.__name__, "add")
        self.assertEqual(add.__doc__, "Складывает два числа.")


class TestCountCalls(unittest.TestCase):
    """Проверка @count_calls."""

    def test_counts_calls(self) -> None:
        @count_calls
        def greet(name: str) -> str:
            return f"Привет, {name}!"

        greet("Мир")
        greet("Python")
        greet("Мир")
        self.assertEqual(greet.call_count, 3)

    def test_counters_are_independent(self) -> None:
        @count_calls
        def first() -> None:
            pass

        @count_calls
        def second() -> None:
            pass

        first()
        first()
        second()
        self.assertEqual(first.call_count, 2)
        self.assertEqual(second.call_count, 1)

    def test_metadata_preserved(self) -> None:
        @count_calls
        def sample() -> None:
            """Документация."""

        self.assertEqual(sample.__name__, "sample")
        self.assertEqual(sample.__doc__, "Документация.")


class TestRetry(unittest.TestCase):
    """Проверка @retry."""

    def test_succeeds_after_failures(self) -> None:
        calls = {"n": 0}

        @retry(times=3)
        def flaky() -> str:
            calls["n"] += 1
            if calls["n"] < 3:
                raise ValueError("ошибка")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(calls["n"], 3)

    def test_raises_last_exception(self) -> None:
        calls = {"n": 0}

        @retry(times=3)
        def always_fails() -> None:
            calls["n"] += 1
            raise ValueError(f"fail {calls['n']}")

        with self.assertRaises(ValueError) as ctx:
            always_fails()
        self.assertEqual(str(ctx.exception), "fail 3")
        self.assertEqual(calls["n"], 3)

    def test_metadata_preserved(self) -> None:
        @retry(times=2)
        def sample() -> None:
            """Документация."""

        self.assertEqual(sample.__name__, "sample")
        self.assertEqual(sample.__doc__, "Документация.")


if __name__ == "__main__":
    unittest.main()
