"""Багнутый скрипт для отладки (ЛР 11, Этап 2).

Вариант: Closure_5 — «Музыкальная библиотека (Playlist Manager)».
В скрипте 7 багов. Найдите их через отладчик (точки останова).
"""

import functools
from typing import Callable, List, Dict, Any, Optional

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]


# ============================================================
# ЗАДАНИЕ 1. Фабрика фильтров треков
# ============================================================

def create_genre_filter(genre: str) -> TrackFilter:
    """Возвращает фильтр, оставляющий только треки заданного жанра."""
    def genre_filter(tracks: List[Track]) -> List[Track]:
        # ИСПРАВЛЕНО (баг 1): было != — оставлялись все жанры, кроме нужного
        return [t for t in tracks if t.get('genre', '') == genre]
    genre_filter.__name__ = f"genre_filter('{genre}')"
    return genre_filter


def create_duration_filter(max_seconds: int) -> TrackFilter:
    """Возвращает фильтр, оставляющий только треки длительностью не более max_seconds секунд."""
    def duration_filter(tracks: List[Track]) -> List[Track]:
        # ИСПРАВЛЕНО (баг 2): ключ 'length' не существует, правильный — 'duration'
        return [t for t in tracks if t.get('duration', 0) <= max_seconds]
    duration_filter.__name__ = f"duration_filter(<={max_seconds}s)"
    return duration_filter


def create_bpm_filter(min_bpm: int, max_bpm: int) -> TrackFilter:
    """Возвращает фильтр, оставляющий треки с темпом (BPM) в заданном диапазоне."""
    def bpm_filter(tracks: List[Track]) -> List[Track]:
        # ИСПРАВЛЕНО (баг 3): границы диапазона должны входить (<=, а не <)
        return [t for t in tracks if min_bpm <= t.get('bpm', 0) <= max_bpm]
    bpm_filter.__name__ = f"bpm_filter({min_bpm}-{max_bpm})"
    return bpm_filter


def create_pipeline(filters: List[TrackFilter]) -> TrackFilter:
    """Возвращает функцию, применяющую список фильтров последовательно (слева направо)."""
    def pipeline(tracks: List[Track]) -> List[Track]:
        result = tracks
        # ИСПРАВЛЕНО (баг 4): применялись только первый и последний фильтры
        for f in filters:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


# ============================================================
# ЗАДАНИЕ 2. Декораторы
# ============================================================

def log_calls(func: Callable) -> Callable:
    """Декоратор, логирующий вызовы функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор, считающий количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator


# ============================================================
# ЗАДАНИЕ 3. Класс-плейлист
# ============================================================

class Playlist:
    """Класс-плейлист, хранящий список треков и применяющий к ним фильтры."""

    # ИСПРАВЛЕНО (баг 5): мутабельный аргумент по умолчанию [] общий для всех объектов
    def __init__(self, tracks: List[Track], history: Optional[List[str]] = None):
        self._tracks = list(tracks)
        self._history = list(history) if history is not None else []

    def __call__(self, filter_func: Callable) -> None:
        """Применяет фильтр к трекам, мутирует объект, обновляет историю."""
        self._tracks = filter_func(self._tracks)
        name = getattr(filter_func, '__name__', str(filter_func))
        self._history.append(name)

    def __len__(self) -> int:
        """Возвращает количество треков в плейлисте."""
        # ИСПРАВЛЕНО (баг 6): __len__ должен возвращать количество треков, а не сумму длительностей
        return len(self._tracks)

    def __str__(self) -> str:
        preview = self._tracks[:3]
        lines = [f"  - {t.get('title', '?')} ({t.get('genre', '?')}, {t.get('duration', '?')} сек)"
                 for t in preview]
        result = "Плейлист:\n" + "\n".join(lines)
        if len(self._tracks) > 3:
            result += f"\n  ... и ещё {len(self._tracks) - 3} треков"
        return result

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def tracks(self) -> List[Track]:
        return list(self._tracks)


# ============================================================
# ЗАДАНИЕ 4. Класс-конвейер обработки треков
# ============================================================

class MusicPipeline:
    """Класс-конвейер, применяющий список фильтров к трекам последовательно."""

    def __init__(self, filters: List[TrackFilter]):
        self._filters = list(filters)

    def process(self, tracks: List[Track]) -> List[Track]:
        """Применяет все фильтры последовательно с логированием."""
        current = list(tracks)
        for f in self._filters:
            name = getattr(f, '__name__', str(f))
            current = f(current)
            print(f"[{name}] осталось треков: {len(current)}")
        print(f"[FINAL] Итоговый результат: {len(current)} треков")
        # ИСПРАВЛЕНО (баг 7): возвращались только названия, а должен — список треков
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self):
        return iter(self._filters)


# ============================================================
# Тестовые данные
# ============================================================

TRACKS = [
    {"title": "Песня ветра",    "genre": "rock",    "duration": 180, "bpm": 120},
    {"title": "Ночной город",    "genre": "pop",     "duration": 210, "bpm": 100},
    {"title": "Осенний блюз",    "genre": "rock",    "duration": 240, "bpm": 80},
    {"title": "Танцуй со мной",  "genre": "pop",     "duration": 190, "bpm": 128},
    {"title": "Рассвет",         "genre": "ambient", "duration": 300, "bpm": 60},
]


# ============================================================
# ДЕМОНСТРАЦИЯ
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Тестирование ИСПРАВЛЕННОГО скрипта (Closure_5)")
    print("=" * 60)

    # Тест 1: Фильтр по жанру 'rock'
    print("\n--- Тест 1: Фильтр по жанру 'rock' ---")
    gf = create_genre_filter("rock")
    result = gf(TRACKS)
    print(f"Треков жанра 'rock': {len(result)} (ожидаем 2)")

    # Тест 2: Фильтр по длительности <= 200
    print("\n--- Тест 2: Фильтр по длительности (<= 200 сек) ---")
    df = create_duration_filter(200)
    result = df(TRACKS)
    print(f"Треков <= 200 сек: {len(result)} (ожидаем 2)")

    # Тест 3: Фильтр по BPM 60-128 включительно
    print("\n--- Тест 3: Фильтр по BPM (60-128 включительно) ---")
    bf = create_bpm_filter(60, 128)
    result = bf(TRACKS)
    # В данных 5 треков с BPM 60, 80, 100, 120, 128 — все лежат в [60; 128] включительно.
    # В исходном задании стояло "ожидаем 4" — это опечатка в условии, правильно 5.
    print(f"Треков с BPM 60-128: {len(result)} (ожидаем 5, включая границы)")

    # Тест 4: Конвейер из 3 фильтров
    print("\n--- Тест 4: Конвейер из 3 фильтров ---")
    pipeline = create_pipeline([
        create_genre_filter("rock"),
        create_duration_filter(200),
        create_bpm_filter(80, 120),
    ])
    result = pipeline(TRACKS)
    print(f"Результат: {len(result)} треков")
    print("Ожидаем: 1 трек (Песня ветра) — все 3 фильтра применены")

    # Тест 5: Независимость объектов
    print("\n--- Тест 5: Независимость объектов ---")
    playlist1 = Playlist(TRACKS)
    playlist2 = Playlist(TRACKS)
    playlist1(create_genre_filter("rock"))
    print(f"История playlist1: {playlist1.history()}")
    print(f"История playlist2: {playlist2.history()} (ожидаем [])")

    # Тест 6: __len__
    print("\n--- Тест 6: __len__ ---")
    playlist = Playlist(TRACKS)
    print(f"len(playlist): {len(playlist)} (ожидаем 5 треков)")

    # Тест 7: Конвейер возвращает результат
    print("\n--- Тест 7: Конвейер возвращает результат ---")
    mp = MusicPipeline([create_genre_filter("pop")])
    result = mp.process(TRACKS)
    print(f"Результат конвейера: {result}")
    print(f"Тип: {type(result).__name__}, элемент: {type(result[0]).__name__ if result else 'N/A'}")
    print("Ожидаем: список словарей треков, а не строк")

    print("\n" + "=" * 60)