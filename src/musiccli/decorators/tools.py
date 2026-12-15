"""Декораторы log_calls, count_calls и retry (Задание 2)"""

import functools
import logging
from typing import Any, Callable

logger = logging.getLogger(__name__)

MAX_ARG_LENGTH = 200
MAX_ITEMS_FOR_FULL_STR = 20


def _format_arg(arg: Any) -> str:
    """Форматирует аргумент: строки — с кавычками, объекты — через __str__.

    Оптимизация по результатам профилирования (ЛР 11, этап 3): большие
    коллекции (тысячи треков) не превращаются в строку целиком — раньше
    str() от списка в 50 000 элементов выполнялся, а затем результат
    обрезался до 200 символов. Теперь для них логируется только размер.
    """
    if isinstance(arg, (list, tuple, set, dict)) and len(arg) > MAX_ITEMS_FOR_FULL_STR:
        return f"<{type(arg).__name__} из {len(arg)} элементов>"
    text = repr(arg) if isinstance(arg, str) else str(arg)
    if len(text) > MAX_ARG_LENGTH:
        text = text[:MAX_ARG_LENGTH] + f"... (всего {len(text)} символов)"
    return text


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Логирует (уровень DEBUG) каждый вызов: имя, аргументы, результат."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_str = ", ".join(_format_arg(a) for a in args)
        kwargs_str = ", ".join(f"{k}={_format_arg(v)}" for k, v in kwargs.items())
        all_args = ", ".join(filter(None, [args_str, kwargs_str]))

        func_name = getattr(func, 'name', func.__name__)
        logger.debug("Вызов '%s' с аргументами (%s)", func_name, all_args)
        result = func(*args, **kwargs)
        logger.debug("Результат: %s", _format_arg(result))
        return result
    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы функции; счётчик доступен как func.call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Повторяет вызов до times раз при исключении; в конце пробрасывает последнее."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    logger.warning(
                        "Попытка %d/%d вызова '%s' не удалась: %s",
                        attempt, times, func.__name__, e,
                    )
            raise last_exception
        return wrapper
    return decorator
