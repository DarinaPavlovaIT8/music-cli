"""Интеграционные тесты CLI: коды выхода 0/1/2/3 и флаг --verbose (бонусы Б2, Б3)."""

import json
import logging

import pytest

import main as cli


@pytest.fixture(autouse=True)
def temp_log_file(tmp_path, monkeypatch):
    """Лог пишется во временную папку, а не в data/app.log проекта."""
    monkeypatch.setattr(cli, "LOG_PATH", tmp_path / "logs" / "app.log")


@pytest.mark.parametrize("content, extra_args, expected_code", [
    (None, [], 1),                       # файла нет
    ("{не json", [], 3),                 # битый JSON
    ("VALID", ["--genre", "pop"], 0),    # корректные данные
], ids=["missing-file", "broken-json", "valid"])
def test_exit_code_matches_input_situation(
    tmp_path, sample_tracks, content, extra_args, expected_code
):
    input_path = tmp_path / "input.json"
    if content == "VALID":
        input_path.write_text(json.dumps(sample_tracks, ensure_ascii=False), encoding="utf-8")
    elif content is not None:
        input_path.write_text(content, encoding="utf-8")

    code = cli.main(["-i", str(input_path), "-o", str(tmp_path / "out.json"), *extra_args])

    assert code == expected_code


def test_unwritable_output_exits_with_2(input_file, tmp_path):
    blocker = tmp_path / "blocker.txt"
    blocker.write_text("файл, а не папка", encoding="utf-8")

    code = cli.main(["-i", str(input_file), "-o", str(blocker / "out.json"), "--genre", "pop"])

    assert code == 2


@pytest.mark.parametrize("extra_args, level", [
    ([], logging.INFO),
    (["-v"], logging.DEBUG),
])
def test_verbose_flag_switches_console_log_level(input_file, tmp_path, extra_args, level):
    cli.main(["-i", str(input_file), "-o", str(tmp_path / "out.json"), *extra_args])

    logger = logging.getLogger("musiccli")
    console = next(h for h in logger.handlers if not isinstance(h, logging.FileHandler))
    assert console.level == level
