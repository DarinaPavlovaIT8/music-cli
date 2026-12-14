"""Декораторы log_calls, count_calls и retry (Задание 2)"""

import functools
from typing import Any, Callable


def _format_arg(arg: Any) -> str:
    """Форматирует аргумент: строки — с кавычками, объекты — через __str__."""
    if isinstance(arg, str):
        return repr(arg)
    return str(arg)


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Логирует каждый вызов: имя, аргументы, результат."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_str = ", ".join(_format_arg(a) for a in args)
        kwargs_str = ", ".join(f"{k}={_format_arg(v)}" for k, v in kwargs.items())
        all_args = ", ".join(filter(None, [args_str, kwargs_str]))

        func_name = getattr(func, 'name', func.__name__)
        print(f"[LOG] Вызов '{func_name}' с аргументами ({all_args})")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {_format_arg(result)}")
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
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
            raise last_exception
        return wrapper
    return decorator
