"""Профилирование music-cli через cProfile и timeit (ЛР 11, этап 3).

Запуск из корня проекта:
    python profiling/run_profile.pу # 50 000 треков
    python profiling/run_profile.py 200000 # свой размер набора

Что делает:
скрипт автоматизирует профилирование
  1. генерирует большой набор треков (на 8 строках из data/input.json
     время измеряется в микросекундах и профилировать нечего, чтобы профилирование было показательным);
  2. cProfile для режимов process / analyze / stats (+ process без и с -v);
  Работает на основном коде (main.py или напрямую на функциях)
  3. timeit: отдельные фильтры и сравнение режимов;
  работает на каждом фильтре
  4. сохраняет результаты в profiling/results/
"""

import contextlib#перехватывает вывод в терминал
import cProfile #показывает, какие функции занимают больше всего времени
import io
import json#
import os#базовые системные операции
import pstats#сортирует и красиво выводит результаты cProfile
import random#генерирует случайные данные
import sys#log
import tempfile#создаёт временные файлы
import timeit #Запускает функцию много раз и считает среднее время
from pathlib import Path#современный и удобный способ работать с путями к файлам

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import main as cli  #Импортирует твой главный файл
from musiccli.decorators.tools import _format_arg  #
from musiccli.factories import (  #
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)

RESULTS = ROOT / "profiling" / "results"
GENRES = ["pop", "rock", "jazz", "ambient", "hiphop"]

ARGS_FILTERS = ["--genre", "pop", "--max-duration", "250", "--min-bpm", "90", "--max-bpm", "140"]


def make_tracks(n: int) -> list:
    rng = random.Random(42)
    return [
        {
            "title": f"Track {i}",
            "artist": f"Artist {i % 500}",
            "genre": rng.choice(GENRES),
            "duration": rng.randint(90, 400),
            "bpm": rng.randint(60, 180),
        }
        for i in range(n)
    ]


def best_time(func, number: int, repeat: int = 3) -> float:
    """Минимум из `repeat` замеров по `number` вызовов (меньше шума от ОС)."""
    return min(timeit.repeat(func, number=number, repeat=repeat))


def run_cli(argv: list) -> int:
    """Запускает main.main, глуша stdout/stderr (чтобы вывод не мешал замерам)."""
    with open(os.devnull, "w", encoding="utf-8") as devnull:
        with contextlib.redirect_stdout(devnull), contextlib.redirect_stderr(devnull):
            return cli.main(argv)


def profile_case(name: str, argv: list) -> float:
    """Профилирует один запуск CLI, сохраняет .prof и топ-20 в .txt."""
    profiler = cProfile.Profile()
    profiler.enable()
    run_cli(argv)
    profiler.disable()

    RESULTS.mkdir(parents=True, exist_ok=True)
    profiler.dump_stats(str(RESULTS / f"{name}.prof"))

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).sort_stats("cumulative")
    stats.print_stats(20)
    (RESULTS / f"cprofile_{name}.txt").write_text(stream.getvalue(), encoding="utf-8")
    return stats.total_tt


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50_000
    tracks = make_tracks(n)
    lines = [f"# Результаты профилирования, N = {n} треков", ""]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        input_path = tmp_dir / "big.json"
        output_path = tmp_dir / "out.json"
        input_path.write_text(json.dumps(tracks, ensure_ascii=False), encoding="utf-8")
        cli.LOG_PATH = tmp_dir / "app.log"  # не засоряем настоящий data/app.log

        base = ["-i", str(input_path)]
        cases = {
            "process": base + ["-o", str(output_path), "--mode", "process"] + ARGS_FILTERS,
            "process_verbose": base + ["-o", str(output_path), "--mode", "process", "-v"] + ARGS_FILTERS,
            "analyze": base + ["--mode", "analyze"] + ARGS_FILTERS,
            "stats": base + ["--mode", "stats"],
        }

        # ---- 3.1 cProfile ----
        lines += ["## cProfile: общее время запуска (с.)", "", "| Сценарий | Время, с |", "|---|---|"]
        for name, argv in cases.items():
            total = profile_case(name, argv)
            lines.append(f"| {name} | {total:.4f} |")
        lines.append("")

        # ---- 3.2 timeit: отдельные фильтры ----
        lines += ["## timeit: фильтры (по 20 вызовов, лучший из 3)", "", "| Фильтр | Время, с |", "|---|---|"]
        filters = {
            "genre_filter(pop)": create_genre_filter("pop"),
            "duration_filter(<=250s)": create_duration_filter(250),
            "bpm_filter(90-140)": create_bpm_filter(90, 140),
        }
        for name, flt in filters.items():
            t = best_time(lambda f=flt: f(tracks), number=20)
            lines.append(f"| {name} | {t:.4f} |")
        lines.append("")

        # ---- 3.2 timeit: сравнение режимов ----
        lines += ["## timeit: режимы CLI (по 5 запусков, лучший из 3)", "", "| Режим | Время, с | На 1 запуск, с |", "|---|---|---|"]
        for name, argv in cases.items():
            t = best_time(lambda a=argv: run_cli(a), number=5)
            lines.append(f"| {name} | {t:.4f} | {t / 5:.4f} |")
        lines.append("")

        # ---- 3.2 timeit: эффект оптимизации log_calls._format_arg ----
        old_style = lambda: str(tracks)[:200]  # noqa: E731 — как было до оптимизации
        t_old = best_time(old_style, number=20)
        t_new = best_time(lambda: _format_arg(tracks), number=20)
        lines += [
            "## timeit: форматирование аргумента для лога (20 вызовов, лучший из 3)",
            "",
            "| Вариант | Время, с |",
            "|---|---|",
            f"| до: str(tracks)[:200] | {t_old:.4f} |",
            f"| после: _format_arg(tracks) | {t_new:.6f} |",
            "",
        ]

        # ---- маленький набор из репозитория (для сравнения) ----
        small = ROOT / "data" / "input.json"
        small_argv = ["-i", str(small), "-o", str(output_path), "--mode", "process", "--genre", "pop"]
        t = best_time(lambda: run_cli(small_argv), number=100)
        lines += [
            "## timeit: data/input.json (8 треков), process --genre pop, 100 запусков (лучший из 3)",
            "",
            f"Итого {t:.4f} с, на 1 запуск {t / 100 * 1000:.3f} мс",
            "",
        ]

    summary = "\n".join(lines)
    (RESULTS / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
