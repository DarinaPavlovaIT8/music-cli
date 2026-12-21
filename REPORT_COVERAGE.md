# Отчёт о покрытии кода (ЛР 12)

Студент: Дарина Павлова, группа ИТ8. Вариант **11 → Closure_5** (музыкальная библиотека), пакет `musiccli`.

## 1. Что сделано

Тесты мигрированы с `unittest` на **pytest**, добавлены фикстуры, параметризация, `pytest.raises` и интеграционные тесты CLI. Всего **25 тестовых функций, 37 тестов** с учётом параметризации.

| Файл | Функций | Тестов | Что покрывает |
|---|:---:|:---:|---|
| `test_factories.py` | 6 | 11 | фабрики: базовый случай, пустой вход, граница, независимость, конвейер, TDD-фильтр |
| `test_decorators.py` | 5 | 8 | `log_calls`, `count_calls`, `retry` (успех и проброс), `functools.wraps` |
| `test_analyzers.py` | 4 | 5 | `Playlist`: `__len__`, `__call__`, `__str__`, `history()` |
| `test_pipeline.py` | 3 | 3 | `MusicPipeline`: `process()`, `__len__`, `__iter__` |
| `test_edge_cases.py` | 4 | 6 | пустые данные, фильтр без совпадений, нет файла, неверный формат |
| `test_cli.py` | 3 | 6 | `main.py`: коды выхода 0/1/2/3, `--verbose` |
| **Итого** | **25** | **37** | |

Используются: `@pytest.fixture` (`sample_tracks`, `input_file`, `make_flaky`, `playlist`, `filters`, автоочистка логгера), `@pytest.mark.parametrize`, `pytest.raises`, встроенные `tmp_path`, `caplog`, `monkeypatch`.

Автотесты исправленного скрипта отладки из ЛР 11 (7 тестов `unittest`) вынесены в `debug/test_debug_fixed.py` и запускаются отдельно: `python -m unittest debug.test_debug_fixed -v`.

## 2. Команды

```bash
pip install -r requirements.txt
pytest tests/ -v
coverage run -m pytest tests/ -v
coverage report
coverage html          # откройте htmlcov/index.html
```

## 3. Вывод `coverage report`

```
Name                                     Stmts   Miss  Cover   Missing
----------------------------------------------------------------------
main.py                                    139     31    78%   59, 74, 78, 80-81, 152, 154-156, 176-188, 195-198, 216, 220, 227-228, 245-248
src/musiccli/__init__.py                     4      0   100%
src/musiccli/analyzers/__init__.py           2      0   100%
src/musiccli/analyzers/analyzer.py          30      4    87%   61-64
src/musiccli/decorators/__init__.py          2      0   100%
src/musiccli/decorators/tools.py            46      0   100%
src/musiccli/factories/__init__.py           2      0   100%
src/musiccli/factories/transformers.py      37      0   100%
src/musiccli/logger.py                      28      2    93%   41-42
src/musiccli/pipeline/__init__.py            2      0   100%
src/musiccli/pipeline/processor.py          22      0   100%
----------------------------------------------------------------------
TOTAL                                      314     37    88%

```

Порог в `.coveragerc` — `fail_under = 70`. Требование ЛР (≥ 70%) выполнено.

## 4. Анализ покрытия

**Модули с наименьшим покрытием:**

- `main.py` — 77%, это самый слабый модуль. Не выполнялись режимы `analyze` и `stats` (строки 176–198), ветки ошибок чтения (папка вместо файла, нет прав доступа), обработка пустого файла и кодировки. Причина: CLI проверяют всего три теста (коды 0/1/3, код 2 и `--verbose`), а режимы `analyze` и `stats` в них не запускаются. Основная логика (фильтры, конвейер, плейлист) покрыта тестами пакета напрямую.
- `analyzers/analyzer.py` — 87%: не выполнялась функция `compute_stats` для непустого плейлиста (строки 61–64). Ветка для пустого плейлиста проверена в `test_edge_cases.py`.
- `logger.py` — 93%: не выполнялась ветка закрытия старых обработчиков при повторном вызове `setup_logging` (строки 41–42).

**Что не учитывается.** Блок `if __name__ == "__main__": sys.exit(main())` исключён в `.coveragerc`: он срабатывает только при прямом запуске скрипта.

**Как поднять покрытие выше 90%.** Добавить параметризованный тест режимов `analyze` и `stats` и тест на повторный вызов `setup_logging`.

**Ограничения метрики.** Покрытие по строкам не доказывает отсутствие ошибок. Поэтому в тестах есть граничные случаи (`duration == лимит`, `bpm == min == max`, пустые данные). Для проверки ветвлений можно запустить `coverage run --branch -m pytest tests/`.

## 5. Бонус Б1: полный цикл TDD для `create_artist_filter`

Новая функция: фильтр треков по исполнителю (подстрока, без учёта регистра).

1. **Красный.** Сначала написан параметризованный тест `test_artist_filter_matches_substring_ignoring_case` (в `tests/test_factories.py`). Запуск `pytest tests/test_factories.py` → ошибка `ImportError: cannot import name 'create_artist_filter' from 'musiccli.factories'`, потому что функции ещё нет.
2. **Зелёный.** Добавлена `create_artist_filter` в `factories/transformers.py` и экспорт в `factories/__init__.py`: ровно столько кода, чтобы тест прошёл.
3. **Рефакторинг.** `artist.casefold()` вынесен из замыкания в переменную `needle` (строка нормализуется один раз, а не для каждого трека), имя фильтра приведено к стилю остальных фабрик (`artist_filter(<имя>)`). Тесты остались зелёными.

## 6. Бонусы

| Бонус | Выполнено |
|---|---|
| Б1 TDD | да, раздел 5 |
| Б2 логирование | `test_verbose_flag_switches_console_log_level`: `-v` переключает консоль между DEBUG и INFO |
| Б3 интеграционные тесты CLI | `test_cli.py`: коды выхода 0/1/2/3 |
| Б5 GitHub Actions | `.github/workflows/tests.yml`, бейдж в README |
