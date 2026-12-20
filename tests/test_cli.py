"""Интеграционные тесты CLI: коды выхода 0/1/2/3 и флаг --verbose (бонусы Б2, Б3)."""

import json
import logging
import os
import subprocess
import sys
from pathlib import Path

import pytest

import main as cli

ROOT = Path(cli.__file__).resolve().parent


@pytest.fixture(autouse=True)
def temp_log_file(tmp_path, monkeypatch):
    """Лог пишется во временную папку, а не в data/app.log проекта."""
    log_path = tmp_path / "logs" / "app.log"
    monkeypatch.setattr(cli, "LOG_PATH", log_path)
    return log_path


@pytest.fixture
def output_path(tmp_path):
    return tmp_path / "out" / "result.json"


# ---------- код 0 ----------

def test_process_mode_saves_filtered_tracks_and_exits_with_0(input_file, output_path, capsys):
    code = cli.main(["-i", str(input_file), "-o", str(output_path), "--genre", "pop"])

    assert code == 0
    saved = json.loads(output_path.read_text(encoding="utf-8"))
    assert [t["title"] for t in saved] == ["Династия", "Живая вода", "Moby Dick"]
    assert "Готово: сохранено 3 треков" in capsys.readouterr().out


def test_process_mode_applies_duration_and_bpm_filters_together(input_file, output_path):
    code = cli.main(["-i", str(input_file), "-o", str(output_path),
                     "--max-duration", "200", "--min-bpm", "100", "--max-bpm", "130"])

    assert code == 0
    saved = json.loads(output_path.read_text(encoding="utf-8"))
    assert [t["title"] for t in saved] == ["Династия", "Moby Dick", "XYZPDQBGS"]


def test_process_mode_without_filters_keeps_all_tracks(input_file, output_path):
    assert cli.main(["-i", str(input_file), "-o", str(output_path)]) == 0
    assert len(json.loads(output_path.read_text(encoding="utf-8"))) == 8


def test_analyze_mode_prints_history_and_size(input_file, capsys):
    code = cli.main(["-i", str(input_file), "-m", "analyze",
                     "--genre", "rock", "--min-bpm", "135"])

    out = capsys.readouterr().out
    assert code == 0
    assert "['genre_filter(rock)', 'bpm_filter(135-inf)']" in out
    assert "Размер плейлиста: 2 треков" in out


def test_analyze_mode_without_filters_leaves_playlist_unchanged(input_file, capsys):
    assert cli.main(["-i", str(input_file), "-m", "analyze"]) == 0
    assert "Размер плейлиста: 8 треков" in capsys.readouterr().out


def test_stats_mode_prints_summary(input_file, capsys):
    assert cli.main(["-i", str(input_file), "-m", "stats"]) == 0
    assert "Количество треков: 8" in capsys.readouterr().out


def test_empty_input_file_exits_with_0(tmp_path, output_path):
    empty = tmp_path / "empty.json"
    empty.write_text("", encoding="utf-8")
    assert cli.main(["-i", str(empty), "-o", str(output_path)]) == 0


# ---------- код 1 ----------

def test_missing_input_file_exits_with_1(tmp_path):
    assert cli.main(["-i", str(tmp_path / "missing.json")]) == 1


def test_directory_instead_of_file_exits_with_1(tmp_path):
    assert cli.main(["-i", str(tmp_path)]) == 1


@pytest.mark.parametrize("error", [PermissionError("нет прав"), OSError("сбой диска")],
                         ids=["permission", "os-error"])
def test_unreadable_input_exits_with_1(input_file, monkeypatch, error):
    def broken_load(path):
        raise error

    monkeypatch.setattr(cli, "load_data", broken_load)
    assert cli.main(["-i", str(input_file)]) == 1


# ---------- код 2 ----------

def test_unwritable_output_exits_with_2(input_file, tmp_path):
    blocker = tmp_path / "blocker.txt"
    blocker.write_text("файл, а не папка", encoding="utf-8")
    bad_output = blocker / "out.json"      # папку внутри файла создать нельзя

    assert cli.main(["-i", str(input_file), "-o", str(bad_output), "--genre", "pop"]) == 2


# ---------- код 3 ----------

def test_broken_json_exits_with_3(tmp_path):
    broken = tmp_path / "broken.json"
    broken.write_text("{не json", encoding="utf-8")
    assert cli.main(["-i", str(broken)]) == 3


def test_wrong_structure_exits_with_3(tmp_path):
    wrong = tmp_path / "wrong.json"
    wrong.write_text(json.dumps({"title": "не список"}), encoding="utf-8")
    assert cli.main(["-i", str(wrong)]) == 3


# ---------- --verbose и логирование (Б2) ----------

def _console_handler():
    logger = logging.getLogger("musiccli")
    return next(h for h in logger.handlers if not isinstance(h, logging.FileHandler))


@pytest.mark.parametrize("extra_args, level", [
    ([], logging.INFO),
    (["-v"], logging.DEBUG),
    (["--verbose"], logging.DEBUG),
])
def test_verbose_flag_switches_console_level(input_file, output_path, extra_args, level):
    cli.main(["-i", str(input_file), "-o", str(output_path), *extra_args])
    assert _console_handler().level == level


def test_log_file_gets_debug_messages_even_without_verbose(input_file, output_path, temp_log_file):
    cli.main(["-i", str(input_file), "-o", str(output_path), "--genre", "pop"])

    text = temp_log_file.read_text(encoding="utf-8")
    assert "[DEBUG]" in text
    assert "[INFO]" in text


def test_error_is_logged_at_error_level(tmp_path, temp_log_file):
    cli.main(["-i", str(tmp_path / "missing.json")])
    assert "[ERROR] Файл не найден" in temp_log_file.read_text(encoding="utf-8")


# ---------- настоящий запуск через subprocess ----------

def _run_script(*args):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, str(ROOT / "main.py"), *args],
        capture_output=True, text=True, encoding="utf-8", env=env, timeout=60,
    )


def test_help_exits_with_0_and_shows_usage():
    result = _run_script("--help")
    assert result.returncode == 0
    assert "music-cli" in result.stdout


def test_missing_required_argument_exits_with_2():
    result = _run_script()
    assert result.returncode == 2
    assert "--input" in result.stderr


def test_unknown_mode_is_rejected_by_argparse(input_file):
    with pytest.raises(SystemExit) as info:
        cli.main(["-i", str(input_file), "--mode", "bogus"])
    assert info.value.code == 2
