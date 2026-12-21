# music-cli

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Version](https://img.shields.io/badge/version-1.0.0-orange)
![Tests](https://github.com/DarinaPavlovaIT8/music-cli/actions/workflows/tests.yml/badge.svg)

Консольная утилита для обработки музыкального плейлиста: фильтрует треки по жанру, длительности и темпу (BPM), показывает историю операций и статистику. Построена на коде лабораторной работы № 8 (замыкания, декораторы, классы-анализатор и конвейер).

Репозиторий: https://github.com/DarinaPavlovaIT8/music-cli

## 1. Название и описание

**music-cli** - CLI-утилита на `argparse`. Читает список треков из JSON-файла, пропускает его через конвейер фильтров и сохраняет результат. Ведёт журнал работы через модуль `logging` в консоль и в файл `data/app.log`.

## 2. Вариант ЛР 8 и предметная область

- Вариант студента: **11** - **Closure_5**
- Предметная область: **«Музыкальная библиотека (Playlist Manager)»**
- Сущности: трек (`title`, `artist`, `genre`, `duration`, `bpm`), плейлист, фильтры треков
- Тип данных на входе: `list[dict]`

## 3. Формат входных данных

Формат **`.json`**, потому что трек - это запись с несколькими полями (название, исполнитель, жанр, длительность, BPM), а такие данные естественно хранить в JSON.

## 4. Структура проекта

```
music-cli/
├── .gitignore
├── LICENSE
├── README.md
├── REPORT.md                  (отчёт ЛР 10)
├── REPORT_DEBUGGING.md        (отчёт об отладке, ЛР 11)
├── REPORT_PROFILING.md        (отчёт о профилировании, ЛР 11)
├── REPORT_COVERAGE.md         (отчёт о покрытии кода, ЛР 12)
├── requirements.txt           (pytest, coverage)
├── pytest.ini                 (настройки pytest)
├── .coveragerc                (настройки coverage)
├── .github/workflows/tests.yml (CI: pytest + coverage)
├── main.py
├── data/
│   ├── input.json
│   ├── output.json            (в .gitignore)
│   └── app.log                (в .gitignore)
├── debug/
│   ├── closure_5_buggy.py     (багнутый скрипт варианта Closure_5)
│   ├── closure_5_fixed.py     (исправленная версия)
│   └── test_debug_fixed.py    (автотесты исправлений, unittest)
├── profiling/
│   ├── run_profile.py         (cProfile + timeit)
│   └── results/               (результаты; *.prof в .gitignore)
├── examples/
│   └── demo_usage.sh
├── src/
│   └── musiccli/
│       ├── __init__.py
│       ├── logger.py          (setup_logging: консоль + файл)
│       ├── factories/         (Задание 1 ЛР8: фабрики-замыкания)
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/        (Задание 2 ЛР8: log_calls, count_calls, retry)
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/         (Задание 3 ЛР8: класс Playlist)
│       │   ├── __init__.py
│       │   └── analyzer.py
│       └── pipeline/          (Задание 4 ЛР8: класс MusicPipeline)
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── conftest.py            (общие фикстуры)
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    ├── test_pipeline.py
    ├── test_edge_cases.py     (граничные случаи, pytest.raises)
    └── test_cli.py            (интеграционные тесты main.py, коды выхода)
```

## 5. Установка и требования

- Python **3.10+**
- Для работы утилиты внешних зависимостей нет (только стандартная библиотека)
- Для тестов нужны `pytest` и `coverage` (см. `requirements.txt`)

```bash
git clone https://github.com/DarinaPavlovaIT8/music-cli.git
cd music-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Проверка импорта пакета из корня проекта:

```bash
PYTHONPATH=src python -c "from musiccli.factories import create_genre_filter; print('OK')"
```

## 6. Примеры запуска

```bash
# Справка
python main.py --help

# Режим process: только поп-треки, подробный вывод
python main.py -i data/input.json -o data/output.json --mode process --genre pop -v

# Режим process: треки до 200 секунд с BPM от 100 до 130
python main.py -i data/input.json --mode process --max-duration 200 --min-bpm 100 --max-bpm 130

# Режим analyze: рок-треки с BPM от 135 (история операций и размер)
python main.py -i data/input.json --mode analyze --genre rock --min-bpm 135

# Режим stats: сводная статистика
python main.py -i data/input.json --mode stats

# Фильтры не заданы: предупреждение, данные без изменений
python main.py -i data/input.json --mode process
```

### Режимы

| Режим | Что делает |
|---|---|
| `process` | Пропускает треки через конвейер `MusicPipeline`, результат сохраняет в `--output` |
| `analyze` | Применяет фильтры через `Playlist`, выводит плейлист, историю операций и размер |
| `stats` | Выводит 5 показателей: количество треков, диапазон длительности, диапазон BPM, уникальные жанры, суммарная длительность |

### Коды выхода

| Код | Ситуация |
|---|---|
| 0 | Успех (в том числе пустой входной файл — с предупреждением) |
| 1 | Файл не найден, путь указывает на папку, нет прав на чтение |
| 2 | Нет прав на запись выходного файла |
| 3 | Битый JSON или неверная структура данных |

## 7. Формат входного файла

`data/input.json` — массив объектов. Обязательные поля: `title` (str), `artist` (str), `genre` (str), `duration` (секунды, число), `bpm` (число).

```json
[
  {
    "title": "Династия",
    "artist": "madk1d",
    "genre": "pop",
    "duration": 190,
    "bpm": 120
  }
]
```

## 8. Аргументы CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
|---|---|---|---|---|---|
| `--input` | `-i` | str | да | — | путь к входному JSON-файлу |
| `--output` | `-o` | str | нет | `data/output.json` | путь к выходному файлу (режим process) |
| `--mode` | `-m` | str (`process`/`analyze`/`stats`) | нет | `process` | режим работы |
| `--verbose` | `-v` | флаг | нет | `False` | в консоли показывать уровень DEBUG (вызовы `@log_calls`, шаги конвейера); без флага — только INFO и выше |
| `--genre` | — | str | нет | `None` | оставить только треки этого жанра |
| `--max-duration` | — | int | нет | `None` | оставить треки длительностью не более N секунд |
| `--min-bpm` | — | int | нет | `None` | минимальный BPM (включительно) |
| `--max-bpm` | — | int | нет | `None` | максимальный BPM (включительно) |
| `--help` | `-h` | — | — | — | справка |

Фильтры `--genre`, `--max-duration`, `--min-bpm`, `--max-bpm` работают в режимах `process` и `analyze`. Если не задан ни один фильтр, выводится предупреждение и данные возвращаются без изменений.

## 9. Тестирование

Тесты написаны на **pytest** (ЛР 12): фикстуры (`tests/conftest.py`), параметризация (`@pytest.mark.parametrize`), `pytest.raises`, встроенные фикстуры `tmp_path`, `caplog`, `capsys`, `monkeypatch`.

```bash
pip install -r requirements.txt       # pytest и coverage

pytest tests/ -v                      # все тесты
pytest tests/test_factories.py -v     # только фабрики
pytest tests/ -k "retry" -v           # тесты по имени
```

| Файл | Функций / тестов | Что проверяет |
|---|:---:|---|
| `test_factories.py` | 6 / 11 | фабрики `create_*_filter`, `create_pipeline`; пустой вход, граница, независимость, TDD-фильтр по исполнителю |
| `test_decorators.py` | 5 / 8 | `@log_calls`, `@count_calls`, `@retry`, сохранение метаданных (`functools.wraps`) |
| `test_analyzers.py` | 4 / 5 | `Playlist`: `__len__`, `__call__`, `__str__`, `history()` |
| `test_pipeline.py` | 3 / 3 | `MusicPipeline`: `process()`, `__len__`, `__iter__` |
| `test_edge_cases.py` | 4 / 6 | пустые данные, фильтр без совпадений, несуществующий файл, невалидный формат (`pytest.raises`) |
| `test_cli.py` | 3 / 6 | интеграция `main.py`: коды выхода 0/1/2/3, флаг `--verbose` |
| **Итого** | **25 / 37** | |

Автотесты исправленного скрипта отладки (ЛР 11) лежат отдельно: `python -m unittest debug.test_debug_fixed -v`.

Каждый тест независим: фикстура `sample_tracks` отдаёт свежий список, логгер `musiccli` очищается автоматически, лог CLI-тестов пишется во временную папку.

**TDD (бонус Б1).** Функция `create_artist_filter` добавлена по циклу «красный → зелёный → рефакторинг», описание — в [REPORT_COVERAGE.md](REPORT_COVERAGE.md).

**CI (бонус Б5).** При каждом `push` GitHub Actions (`.github/workflows/tests.yml`) запускает `pytest` и `coverage`; статус виден в бейдже `Tests` вверху README.

## 10. Покрытие кода

```bash
coverage run -m pytest tests/ -v   # запуск тестов с измерением покрытия
coverage report                    # таблица в терминале (порог 70% задан в .coveragerc)
coverage html                      # HTML-отчёт: открыть htmlcov/index.html
```

Результат (подробный вывод и анализ — в [REPORT_COVERAGE.md](REPORT_COVERAGE.md)):

```
TOTAL                                           301     36    88%
```

Настройки в `.coveragerc`: измеряется код проекта (`main.py` и `src/`), тесты, `debug/` и `profiling/` исключены; блок `if __name__ == "__main__":` не учитывается.

## 11. Логирование

Все `print()` в пакете `src/musiccli/` заменены на модуль `logging` (`print` остался только в `main.py` для вывода результата пользователю: плейлист, статистика, «Готово»). Настройка — в [`src/musiccli/logger.py`](src/musiccli/logger.py), функция `setup_logging(log_file, verbose)`.

| Уровень | Когда используется | Пример |
|---|---|---|
| `DEBUG` | детали работы: аргументы, вызовы `@log_calls`, шаги конвейера | `Шаг 1: genre_filter(pop) -> 3 треков: [...]` |
| `INFO` | основные события | `Загружен файл: data/input.json (8 записей)` |
| `WARNING` | нештатное, но не критичное | `Фильтры не заданы — возвращаю исходные данные`, `Файл пустой` |
| `ERROR` | ошибка, после которой программа завершается с кодом ≠ 0 | `Файл не найден: data/missing.json` |

- **Консоль** (stderr): без `-v` — `INFO` и выше, с `-v` — все сообщения, включая `DEBUG`.
- **Файл** `data/app.log`: всегда пишется **всё** (`DEBUG` и выше), режим дозаписи `"a"`, кодировка UTF-8. Файл ротируется (`RotatingFileHandler`, 1 МБ, 3 резервные копии).
- **Формат:** `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.

```bash
python main.py -i data/input.json --mode process --genre pop        # в консоли только INFO+
python main.py -i data/input.json --mode process --genre pop -v     # в консоли и DEBUG
cat data/app.log                                                    # полный журнал
```

Декоратор `@log_calls` пишет вызов и результат через `logger.debug()`, `MusicPipeline.process()` логирует каждый шаг через `logger.debug()`, `@retry` пишет неудачные попытки через `logger.warning()`.

## 12. Отладка

Для этапа 2 ЛР 11 найдены и исправлены 7 багов в скрипте варианта Closure_5 (`debug/closure_5_buggy.py` → `debug/closure_5_fixed.py`). Таблица багов — в [REPORT_DEBUGGING.md](REPORT_DEBUGGING.md); правильность исправлений проверяет `debug/test_debug_fixed.py`.

Как запускать отладчик:

| Среда | Точка останова | Запуск отладки |
|---|---|---|
| VS Code | клик слева от номера строки (красная точка) | `F5` (конфигурация «Python File») |
| PyCharm | клик слева от номера строки | `Shift + F9` |
| pdb | вставить `import pdb; pdb.set_trace()` (или `breakpoint()`) | `python debug/closure_5_buggy.py` в терминале |

Основные действия: `F10` — Step Over (шаг без захода в функцию), `F11` — Step Into (зайти в функцию), `Shift+F11` — Step Out, панели Variables / Watch — значения переменных. В `pdb`: `n` (next), `s` (step), `c` (continue), `p выражение` (print), `l` (list), `q` (quit).

Отладку проекта с аргументами командной строки в VS Code удобно запускать так (`.vscode/launch.json`, папка в `.gitignore`):

```json
{
  "configurations": [{
    "name": "music-cli process",
    "type": "debugpy",
    "request": "launch",
    "program": "${workspaceFolder}/main.py",
    "args": ["-i", "data/input.json", "--mode", "process", "--genre", "pop", "-v"]
  }]
}
```

## 13. Профилирование

Отчёт с результатами и рекомендациями — [REPORT_PROFILING.md](REPORT_PROFILING.md).

```bash
# cProfile из командной строки (сортировка по накопленному времени)
python -m cProfile -s cumulative main.py -i data/input.json --mode process --genre pop

# сохранить дамп и открыть через pstats
python -m cProfile -o profiling/results/process.prof main.py -i data/input.json --mode process --genre pop
python -m pstats profiling/results/process.prof

# полный набор замеров (cProfile + timeit) на 50 000 сгенерированных треков
python profiling/run_profile.py
python profiling/run_profile.py 200000    # другой размер набора
```

Пример замера через `timeit`:

```python
import timeit
from musiccli.factories import create_genre_filter

time = timeit.timeit(lambda: create_genre_filter("pop")(tracks), number=1000)
print(f"Время 1000 вызовов genre_filter: {time:.4f} сек")
```

Файлы `*.prof` и `*.out` исключены из репозитория через `.gitignore`.

## 14. Автор

Дарина Павлова, группа ИТ8. GitHub: [DarinaPavlovaIT8](https://github.com/DarinaPavlovaIT8)
