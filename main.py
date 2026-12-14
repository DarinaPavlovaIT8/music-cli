"""music-cli: консольная утилита для обработки музыкального плейлиста"""

import argparse
import contextlib
import io
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from musiccli import MusicPipeline, Playlist, __version__  # noqa: E402
from musiccli.analyzers import compute_stats  # noqa: E402
from musiccli.decorators import log_calls  # noqa: E402
from musiccli.factories import (  # noqa: E402
    Track,
    TrackFilter,
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)

LOG_PATH = Path(__file__).resolve().parent / "data" / "app.log"

EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_OUTPUT_ERROR = 2
EXIT_FORMAT_ERROR = 3

REQUIRED_FIELDS: Dict[str, Any] = {
    "title": str,
    "artist": str,
    "genre": str,
    "duration": (int, float),
    "bpm": (int, float),
}


class DataFormatError(ValueError):
    """Входной файл имеет неверный формат или структуру."""


def write_log(level: str, message: str) -> None:
    """Дописывает строку в data/app.log: [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"[{timestamp}][{level}] {message}\n")
    except OSError as exc:
        print(f"Предупреждение: не удалось записать журнал: {exc}", file=sys.stderr)


def warn(message: str) -> None:
    """Выводит предупреждение и пишет его в журнал."""
    print(f"Предупреждение: {message}", file=sys.stderr)
    write_log("WARNING", message)


def fail(message: str, code: int) -> int:
    """Выводит сообщение об ошибке, пишет в журнал, возвращает код выхода."""
    print(f"Ошибка: {message}", file=sys.stderr)
    write_log("ERROR", message)
    write_log("ERROR", f"Завершение работы с кодом {code}")
    return code


def validate_tracks(raw: Any) -> List[Track]:
    """Проверяет, что данные — список треков с нужными полями."""
    if not isinstance(raw, list):
        raise DataFormatError("корневой элемент JSON должен быть списком треков")
    for index, item in enumerate(raw, 1):
        if not isinstance(item, dict):
            raise DataFormatError(f"запись №{index} не является объектом")
        for field, expected in REQUIRED_FIELDS.items():
            if field not in item:
                raise DataFormatError(f"в записи №{index} нет поля '{field}'")
            value = item[field]
            if isinstance(value, bool) or not isinstance(value, expected):
                raise DataFormatError(
                    f"поле '{field}' в записи №{index} имеет неверный тип"
                )
    return raw


def load_data(path: Path) -> List[Track]:
    """Читает и проверяет входной JSON-файл. Пустой файл даёт пустой список."""
    if path.is_dir():
        raise IsADirectoryError(str(path))
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise DataFormatError("файл не в кодировке UTF-8") from exc
    if not text.strip():
        warn(f"файл пустой: {path}. Продолжаю с пустыми данными")
        return []
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DataFormatError(
            f"некорректный JSON (строка {exc.lineno}, столбец {exc.colno}): {exc.msg}"
        ) from exc
    return validate_tracks(raw)


def save_data(path: Path, data: List[Track]) -> None:
    """Сохраняет результат в JSON, создавая недостающие папки."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="music-cli: обработка музыкального плейлиста (JSON).",
        epilog=(
            "Примеры:\n"
            "  python main.py -i data/input.json --mode process --genre pop -v\n"
            "  python main.py -i data/input.json --mode analyze --min-bpm 100 --max-bpm 130\n"
            "  python main.py -i data/input.json --mode stats\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--input", required=True, type=str,
        help="путь к входному JSON-файлу с треками",
    )
    parser.add_argument(
        "-o", "--output", type=str, default="data/output.json",
        help="путь к выходному файлу, режим process (по умолчанию: %(default)s)",
    )
    parser.add_argument(
        "-m", "--mode", choices=["process", "analyze", "stats"], default="process",
        help="режим работы (по умолчанию: %(default)s)",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="подробный вывод: вызовы функций и шаги конвейера",
    )
    parser.add_argument(
        "--genre", type=str, default=None,
        help="оставить только треки заданного жанра, например pop",
    )
    parser.add_argument(
        "--max-duration", type=int, default=None,
        help="оставить треки длительностью не более N секунд",
    )
    parser.add_argument(
        "--min-bpm", type=int, default=None,
        help="минимальный темп (BPM), включительно",
    )
    parser.add_argument(
        "--max-bpm", type=int, default=None,
        help="максимальный темп (BPM), включительно",
    )
    return parser.parse_args(argv)


def build_filters(args: argparse.Namespace) -> List[TrackFilter]:
    """Собирает список фильтров из фабрик ЛР 8 по заданным аргументам."""
    filters: List[TrackFilter] = []
    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
    if args.max_duration is not None:
        filters.append(create_duration_filter(args.max_duration))
    if args.min_bpm is not None or args.max_bpm is not None:
        low = args.min_bpm if args.min_bpm is not None else 0
        high = args.max_bpm if args.max_bpm is not None else float("inf")
        filters.append(create_bpm_filter(low, high))
    return filters


def mode_process(data: List[Track], args: argparse.Namespace) -> List[Track]:
    """Собирает конвейер из фабрик по аргументам и применяет его."""
    filters = build_filters(args)
    if not filters:
        warn("Фильтры не заданы — возвращаю исходные данные")
        return data
    pipeline = MusicPipeline(filters)
    process: Callable[[List[Track]], List[Track]] = (
        log_calls(pipeline.process) if args.verbose else pipeline.process
    )
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        result = process(data)
    output = buffer.getvalue()
    if args.verbose:
        print(output, end="")
    for line in output.splitlines():
        if line.startswith("Шаг"):
            write_log("INFO", f"Конвейер: {line}")
    return result


def mode_analyze(data: List[Track], args: argparse.Namespace) -> None:
    """Применяет фильтры через Playlist, показывает историю и размер."""
    playlist = Playlist(data)
    filters = build_filters(args)
    if not filters:
        warn("Фильтры не заданы — плейлист остаётся без изменений")
    for track_filter in filters:
        step = log_calls(track_filter) if args.verbose else track_filter
        playlist(step)
        write_log(
            "INFO",
            f"Применён фильтр: {track_filter.__name__} -> {len(playlist)} треков",
        )
    print(playlist)
    print(f"История операций: {playlist.history()}")
    print(f"Размер плейлиста: {len(playlist)} треков")
    write_log(
        "INFO",
        f"Анализ завершён: история {playlist.history()}, размер {len(playlist)}",
    )


def mode_stats(data: List[Track], args: argparse.Namespace) -> None:
    """Выводит сводную статистику по данным."""
    stats = compute_stats(Playlist(data))
    for label, value in stats.items():
        print(f"{label}: {value}")
    write_log("INFO", f"Статистика: {stats}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Точка входа: связывает аргументы, ввод-вывод и пакет musiccli."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск music-cli версии {__version__}")
    write_log("INFO", f"Режим: {args.mode}")
    write_log("INFO", f"Аргументы: {vars(args)}")
    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        data = load_data(input_path)
    except FileNotFoundError:
        return fail(f"Файл не найден: {input_path}", EXIT_INPUT_ERROR)
    except IsADirectoryError:
        return fail(
            f"Указана папка, а не файл: {input_path}", EXIT_INPUT_ERROR
        )
    except PermissionError:
        return fail(
            f"Нет прав на чтение файла: {input_path}", EXIT_INPUT_ERROR
        )
    except DataFormatError as exc:
        return fail(
            f"Неверный формат файла {input_path}: {exc}", EXIT_FORMAT_ERROR
        )
    except OSError as exc:
        return fail(
            f"Не удалось прочитать файл {input_path}: {exc}", EXIT_INPUT_ERROR
        )
    write_log("INFO", f"Загружен файл: {input_path} ({len(data)} записей)")

    if args.mode == "process":
        result = mode_process(data, args)
        try:
            save_data(output_path, result)
        except OSError as exc:
            reason = exc.strerror or str(exc)
            return fail(
                f"Не удалось записать файл {output_path}: {reason}",
                EXIT_OUTPUT_ERROR,
            )
        write_log("INFO", f"Результат сохранён: {output_path} ({len(result)} записей)")
        print(f"Готово: сохранено {len(result)} треков в {output_path}")
    elif args.mode == "analyze":
        mode_analyze(data, args)
    else:
        mode_stats(data, args)

    write_log("INFO", "Завершение работы с кодом 0")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
