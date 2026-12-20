"""Тесты декораторов log_calls, count_calls, retry (Задание 2 ЛР 8) на pytest."""

import logging

import pytest

from musiccli.decorators import count_calls, log_calls, retry
from musiccli.factories import create_genre_filter


@pytest.fixture
def make_flaky():
    """Фабрика «нестабильных» функций: первые `failures` вызовов падают."""
    def factory(failures: int):
        state = {"calls": 0}

        def load_track():
            state["calls"] += 1
            if state["calls"] <= failures:
                raise ConnectionError("сбой загрузки")
            return "загружен"

        load_track.state = state
        return load_track

    return factory


# ---------- @log_calls ----------

def test_log_calls_returns_original_result(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        assert add(2, 3) == 5


def test_log_calls_logs_call_and_result_at_debug_level(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        add(2, 3)

    assert [r.levelname for r in caplog.records] == ["DEBUG", "DEBUG"]
    assert "Вызов 'add' с аргументами (2, 3)" in caplog.messages[0]
    assert "Результат: 5" in caplog.messages[1]


def test_log_calls_logs_keyword_arguments(caplog):
    @log_calls
    def add(a, b=0):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        add(1, b=2)

    assert "b=2" in caplog.messages[0]


def test_log_calls_uses_name_attribute_of_filters(caplog, sample_tracks):
    logged = log_calls(create_genre_filter("pop"))

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        logged(sample_tracks)

    assert "genre_filter(pop)" in caplog.messages[0]


def test_log_calls_summarizes_large_collections(caplog):
    @log_calls
    def size(items):
        return len(items)

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        assert size(list(range(25))) == 25

    assert "<list из 25 элементов>" in caplog.messages[0]


def test_log_calls_truncates_very_long_strings(caplog):
    @log_calls
    def echo(text):
        return text

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        echo("x" * 300)

    assert "всего 302 символов" in caplog.messages[0]


# ---------- @count_calls ----------

def test_count_calls_increments_on_every_call():
    @count_calls
    def greet(name):
        return f"Привет, {name}!"

    for name in ("А", "Б", "В"):
        greet(name)

    assert greet.call_count == 3


def test_count_calls_starts_from_zero_and_returns_result():
    @count_calls
    def double(x):
        return x * 2

    assert double.call_count == 0
    assert double(4) == 8


def test_count_calls_counters_are_independent_between_functions():
    @count_calls
    def first():
        return 1

    @count_calls
    def second():
        return 2

    first()
    first()
    second()

    assert (first.call_count, second.call_count) == (2, 1)


# ---------- @retry ----------

def test_retry_succeeds_after_several_failures(make_flaky, caplog):
    load = make_flaky(failures=2)

    with caplog.at_level(logging.WARNING, logger="musiccli"):
        result = retry(times=3)(load)()

    assert result == "загружен"
    assert load.state["calls"] == 3
    assert len(caplog.records) == 2      # по одному предупреждению на неудачу


def test_retry_raises_last_exception_after_all_attempts(make_flaky, caplog):
    load = make_flaky(failures=10)

    with caplog.at_level(logging.WARNING, logger="musiccli"):
        with pytest.raises(ConnectionError, match="сбой загрузки"):
            retry(times=3)(load)()

    assert load.state["calls"] == 3


def test_retry_does_not_repeat_successful_call(make_flaky):
    load = make_flaky(failures=0)

    assert retry(times=5)(load)() == "загружен"
    assert load.state["calls"] == 1


# ---------- functools.wraps ----------

@pytest.mark.parametrize("decorator", [log_calls, count_calls, retry(times=2)],
                         ids=["log_calls", "count_calls", "retry"])
def test_decorator_preserves_function_metadata(decorator):
    def get_duration(track):
        """Возвращает длительность трека."""
        return track["duration"]

    wrapped = decorator(get_duration)

    assert wrapped.__name__ == "get_duration"
    assert wrapped.__doc__ == "Возвращает длительность трека."
    assert wrapped.__wrapped__ is get_duration
