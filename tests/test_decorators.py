"""Тесты декораторов log_calls, count_calls, retry (Задание 2 ЛР 8) на pytest."""

import logging

import pytest

from musiccli.decorators import count_calls, log_calls, retry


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


@pytest.mark.parametrize("argument, logged_text", [
    ([1, 2], "[1, 2]"),
    (list(range(25)), "<list из 25 элементов>"),   # большие коллекции сокращаются
])
def test_log_calls_returns_result_and_logs_call(caplog, argument, logged_text):
    @log_calls
    def echo(value):
        return value

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        assert echo(argument) == argument

    assert "Вызов 'echo'" in caplog.messages[0]
    assert logged_text in caplog.messages[0]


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


def test_retry_succeeds_after_several_failures(make_flaky, caplog):
    load = make_flaky(failures=2)

    with caplog.at_level(logging.WARNING, logger="musiccli"):
        assert retry(times=3)(load)() == "загружен"

    assert load.state["calls"] == 3
    assert len(caplog.records) == 2      # по предупреждению на каждую неудачу


def test_retry_raises_last_exception_after_all_attempts(make_flaky):
    load = make_flaky(failures=10)

    with pytest.raises(ConnectionError, match="сбой загрузки"):
        retry(times=3)(load)()

    assert load.state["calls"] == 3


@pytest.mark.parametrize("decorator", [log_calls, retry(times=2)], ids=["log_calls", "retry"])
def test_decorator_preserves_function_metadata(decorator):
    def get_duration(track):
        """Возвращает длительность трека."""
        return track["duration"]

    wrapped = decorator(get_duration)

    assert wrapped.__name__ == "get_duration"
    assert wrapped.__doc__ == "Возвращает длительность трека."
