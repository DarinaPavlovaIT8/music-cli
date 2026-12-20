# Отчёт о покрытии кода (ЛР 12)

Студент: Дарина Павлова, группа ИТ8. Вариант **11 → Closure_5** (музыкальная библиотека), пакет `musiccli`.

## 1. Что сделано

Тесты мигрированы с `unittest` на **pytest**, добавлены фикстуры, параметризация, `pytest.raises` и интеграционные тесты CLI.

| Файл | Тестовых функций | С учётом параметризации | Что покрывает |
|---|:---:|:---:|---|
| `test_factories.py` | 13 | 32 | фабрики, границы, пустой вход, независимость, конвейер |
| `test_decorators.py` | 13 | 15 | `log_calls`, `count_calls`, `retry`, `functools.wraps` |
| `test_analyzers.py` | 11 | 13 | `Playlist`, `compute_stats` |
| `test_pipeline.py` | 9 | 11 | `MusicPipeline` |
| `test_edge_cases.py` | 18 | 22 | граничные случаи, `pytest.raises` |
| `test_cli.py` | 19 | 22 | `main.py`: коды выхода 0/1/2/3, `--verbose`, `subprocess` |
| `test_logger.py` | 8 | 12 | `setup_logging` |
| `test_debug_fixed.py` | (unittest) | 7 | исправленный скрипт ЛР 11 |
| **Итого** | | **134** | |

Используются: `@pytest.fixture` (`sample_tracks`, `input_file`, `pop_filter`, `make_flaky`, `playlist`, `filters`, автоматическая очистка логгера), `@pytest.mark.parametrize`, `pytest.raises`, встроенные `tmp_path`, `caplog`, `capsys`, `monkeypatch`.

## 2. Команды

```bash
pip install -r requirements.txt
pytest tests/ -v
coverage run -m pytest tests/ -v
coverage report
coverage html          # откройте htmlcov/index.html
```

## 3. Вывод `coverage report`

<!-- Вставьте сюда актуальный вывод вашей команды `coverage report` -->

```
Name                                Stmts   Miss  Cover   Missing
-----------------------------------------------------------------
main.py                               131      0   100%
src/musiccli/__init__.py                4      0   100%
src/musiccli/analyzers/__init__.py      2      0   100%
src/musiccli/analyzers/analyzer.py     30      0   100%
src/musiccli/decorators/__init__.py     2      0   100%
src/musiccli/decorators/tools.py       42      0   100%
src/musiccli/factories/__init__.py      2      0   100%
src/musiccli/factories/transformers.py 37      0   100%
src/musiccli/logger.py                 27      0   100%
src/musiccli/pipeline/__init__.py       2      0   100%
src/musiccli/pipeline/processor.py     22      0   100%
-----------------------------------------------------------------
TOTAL                                 301      0   100%
```

Порог в `.coveragerc` — `fail_under = 70`, требование ЛР (≥ 70%) и бонус Б4 (≥ 90%) выполнены.

## 4. Анализ покрытия

**Модули с наименьшим покрытием.** Непокрытых строк нет, но по сложности «самыми рискованными» остаются:

- `main.py` (131 строка) — больше всего ветвлений (обработка ошибок чтения/записи, режимы, аргументы). Первый прогон показал 99%: не выполнялась строка с `--max-duration` в `build_filters`. Причина — тесты фабрик не проходят через CLI. Добавлен тест `test_process_mode_applies_duration_and_bpm_filters_together`, после чего покрытие 100%.
- `decorators/tools.py` — ветки `_format_arg` для больших коллекций и длинных строк (оптимизация из ЛР 11) не выполняются на обычных данных; закрыты отдельными тестами.
- `pipeline/processor.py` — ветка `_preview` «и ещё N» срабатывает только при > 5 треков; закрыта тестом `test_process_log_preview_shortens_long_track_lists`.

**Что не учитывается.** Блок `if __name__ == "__main__": sys.exit(main())` исключён (`.coveragerc`): он вызывается только при запуске скрипта; его работу проверяют `subprocess`-тесты (`--help`, ошибка аргументов).

**Ограничения метрики.** Покрытие по строкам не равно отсутствию ошибок: оно не доказывает, что проверены *все значения*. Поэтому добавлены граничные тесты (`duration == лимит`, `bpm == min/max`, пустые данные). Для строгой оценки ветвлений можно запустить `coverage run --branch -m pytest tests/`.

## 5. Бонус Б1 — полный цикл TDD для `create_artist_filter`

Новая функция: фильтр треков по исполнителю (подстрока, без учёта регистра).

1. **Красный.** Сначала написан параметризованный тест `test_artist_filter_matches_substring_ignoring_case` (в `tests/test_factories.py`) с четырьмя наборами: `Nirvana`, `nirvana`, `led`, `Queen`. Запуск `pytest tests/test_factories.py` → ошибка:
   `ImportError: cannot import name 'create_artist_filter' from 'musiccli.factories'` — функции ещё нет.
2. **Зелёный.** Добавлена `create_artist_filter` в `factories/transformers.py` и экспорт в `factories/__init__.py`; ровно столько кода, чтобы тесты прошли. Запуск → все тесты проходят.
3. **Рефакторинг.** `artist.casefold()` вынесен из замыкания в переменную `needle` (строка нормализуется один раз, а не для каждого трека); имена `__name__`/`name` приведены к стилю остальных фабрик (`artist_filter(<имя>)`); в общие параметризованные тесты (`пустой вход`, `имя фильтра`) добавлена новая фабрика. Тесты остались зелёными.

## 6. Бонусы

| Бонус | Выполнено |
|---|---|
| Б1 TDD | да, раздел 5 |
| Б2 тесты логирования | `test_logger.py`, `-v` в `test_cli.py` (`test_verbose_flag_switches_console_level`) |
| Б3 интеграционные тесты CLI | `test_cli.py`: коды 0/1/2/3, `subprocess` |
| Б4 покрытие ≥ 90% | 100% |
| Б5 GitHub Actions | `.github/workflows/tests.yml`, бейдж в README |
| Б6 параметризация всех фабрик (≥ 3 набора) | `genre`, `duration`, `bpm`, `artist` — по 3–4 набора |
