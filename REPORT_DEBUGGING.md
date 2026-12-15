# Отчёт об отладке (ЛР 11, этап 2)

- **Вариант:** 11 → **Closure_5** («Музыкальная библиотека / Playlist Manager»)
- **Исходный багнутый скрипт:** [`debug/closure_5_buggy.py`](debug/closure_5_buggy.py)
- **Исправленный скрипт:** [`debug/closure_5_fixed.py`](debug/closure_5_fixed.py)
- **Автотесты исправлений:** [`tests/test_debug_fixed.py`](tests/test_debug_fixed.py) (7 тестов — на багнутой версии все 7 падают, на исправленной проходят)
- **IDE:** <!-- ЗАПОЛНИ: VS Code / PyCharm / pdb -->
- **Способ поиска:** точки останова (breakpoints), пошаговое выполнение (Step Over / Step Into), панель Variables / Watch. `print()` для поиска багов не использовался.

Номера строк указаны для файла `debug/closure_5_buggy.py`.

## Найденные баги (7 из 7)

| № | Строка | Как проявлялся | Как нашёл (отладчик) | Как исправил |
|---|--------|----------------|----------------------|--------------|
| 1 | 31, `create_genre_filter` | Фильтр по жанру `rock` вернул 3 трека вместо 2, причём не рок (`pop`, `ambient`) | Breakpoint на строке 31 внутри `genre_filter`. В Variables: `genre = 'rock'`, на шаге Step Over в генераторе видно, что для трека с `genre='pop'` условие `'pop' != 'rock'` даёт `True`, и трек остаётся | Заменил `!=` на `==` |
| 2 | 39, `create_duration_filter` | Фильтр `<= 200` сек вернул все 5 треков вместо 2 | Breakpoint на строке 39. В Watch: `t.get('length', 0)` всегда `0` (ключа нет, в треке ключ `duration`), поэтому `0 <= 200` истинно для каждого трека | Заменил ключ `'length'` на `'duration'` |
| 3 | 47, `create_bpm_filter` | Диапазон BPM 60–128 вернул 3 трека: пропали треки на границах (60 и 128) | Breakpoint на строке 47, `min_bpm=60`, `max_bpm=128`. Для трека `bpm=128` в Watch выражение `60 < 128 < 128` → `False`; то же для `bpm=60` | Заменил строгие `<` на нестрогие `<=` |
| 4 | 56, `create_pipeline` | Конвейер из 3 фильтров дал 1 трек, фильтр по длительности вообще не применялся | Breakpoint на строке 56. В Variables: `filters` содержит 3 элемента, а `selected` — только 2 (`filters[0]` и `filters[-1]`). Step Over по циклу: итераций две, а не три | Убрал `selected`, цикл идёт по всем `filters` |
| 5 | 112, `Playlist.__init__` | История `playlist2` не пустая, хотя фильтр применяли только к `playlist1` | Breakpoint в `__init__`. Создал два `Playlist`; в Watch выражение `Playlist.__init__.__defaults__` показывает один общий список `[]`, а `playlist1._history is playlist2._history` → `True` | Аргумент по умолчанию `history=None`; в теле `self._history = list(history) if history is not None else []` |
| 6 | 124, `Playlist.__len__` | `len(playlist)` вернул 1120 вместо 5 | Breakpoint на строке 124 при вызове `len(playlist)`. В Variables видно, что `self._tracks` — 5 элементов, а метод возвращает `sum` их длительностей | Заменил на `return len(self._tracks)` |
| 7 | 161, `MusicPipeline.process` | `process()` вернул список строк (`['Песня ветра', ...]`) вместо списка треков | Breakpoint на строке `return` в `process`. В Variables `current` — список словарей, а возвращается list comprehension с `t.get('title')` | Заменил на `return current` |

## Замечание по заданию (тест 3)

В демонстрационном блоке исходного скрипта для теста 3 написано «ожидаем 4, включая границы». В тестовых данных пять треков с BPM 120, 100, 80, 128 и 60, и все они лежат в диапазоне [60; 128] включительно, поэтому правильный ответ — **5**. В `closure_5_fixed.py` ожидаемое значение исправлено на 5 с комментарием; в автотестах также проверяется 5.

## Результат

```
$ python debug/closure_5_buggy.py   # до исправлений: тесты 1–7 дают неверные значения
$ python debug/closure_5_fixed.py   # после: все 7 демонстрационных проверок дают ожидаемое
$ python -m unittest tests.test_debug_fixed -v
Ran 7 tests ... OK
```
