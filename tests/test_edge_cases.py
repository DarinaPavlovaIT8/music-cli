"""Граничные случаи и обработка исключений (ЛР 12, часть 4)."""

import json
import logging

import pytest

import main as cli
from musiccli.analyzers import Playlist, compute_stats
from musiccli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)
from musiccli.pipeline import MusicPipeline

BASE = {"title": "A", "artist": "B", "genre": "pop", "duration": 100, "bpm": 100}


# ---------- пустые входные данные ----------

def test_empty_data_gives_empty_result_in_pipeline():
    assert MusicPipeline([create_genre_filter("pop")]).process([]) == []


def test_empty_data_gives_placeholder_stats():
    stats = compute_stats(Playlist([]))
    assert stats["Количество треков"] == "0"
    assert stats["Уникальные жанры"] == "нет данных"


def test_empty_input_file_loads_as_empty_list_with_warning(tmp_path, caplog):
    path = tmp_path / "empty.json"
    path.write_text("  \n", encoding="utf-8")

    with caplog.at_level(logging.WARNING, logger="musiccli"):
        assert cli.load_data(path) == []

    assert "Файл пустой" in caplog.text


# ---------- один элемент / все проходят / никто не проходит / граница ----------

def test_single_track_is_processed_correctly(sample_tracks):
    result = create_genre_filter("pop")(sample_tracks[:1])
    assert [t["title"] for t in result] == ["Династия"]


def test_size_is_unchanged_when_all_tracks_pass_filter(sample_tracks):
    assert len(create_duration_filter(10_000)(sample_tracks)) == len(sample_tracks)


def test_result_is_empty_when_no_track_passes_filter(sample_tracks):
    assert create_bpm_filter(1000, 2000)(sample_tracks) == []


def test_track_exactly_on_duration_limit_passes_filter(sample_tracks):
    assert len(create_duration_filter(150)(sample_tracks)) == 1  # «Борода», 150 с


# ---------- отсутствующий ключ ----------

def test_filter_raises_key_error_for_record_without_genre():
    with pytest.raises(KeyError):
        create_genre_filter("pop")([{"title": "A"}])


def test_validation_reports_missing_field_clearly(sample_tracks):
    del sample_tracks[0]["genre"]
    with pytest.raises(cli.DataFormatError, match="нет поля 'genre'"):
        cli.validate_tracks(sample_tracks)


# ---------- невалидный формат данных ----------

@pytest.mark.parametrize("raw, message", [
    ({"title": "A"}, "списком"),
    ([1, 2], "не является объектом"),
    ([{"title": "A"}], "нет поля 'artist'"),
    ([{**BASE, "duration": "100"}], "неверный тип"),
    ([{**BASE, "bpm": True}], "неверный тип"),
], ids=["root-not-list", "item-not-dict", "missing-field", "str-duration", "bool-bpm"])
def test_validate_tracks_rejects_invalid_structure(raw, message):
    with pytest.raises(cli.DataFormatError, match=message):
        cli.validate_tracks(raw)


def test_validate_tracks_accepts_float_numbers():
    tracks = [{**BASE, "duration": 99.5, "bpm": 120.5}]
    assert cli.validate_tracks(tracks) == tracks


def test_load_data_rejects_broken_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("[{", encoding="utf-8")
    with pytest.raises(cli.DataFormatError, match="некорректный JSON"):
        cli.load_data(path)


def test_load_data_rejects_non_utf8_file(tmp_path):
    path = tmp_path / "binary.json"
    path.write_bytes(b"\xff\xfe\x00[")
    with pytest.raises(cli.DataFormatError, match="UTF-8"):
        cli.load_data(path)


# ---------- файлы ----------

def test_load_data_raises_for_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        cli.load_data(tmp_path / "missing.json")


def test_load_data_raises_for_directory(tmp_path):
    with pytest.raises(IsADirectoryError):
        cli.load_data(tmp_path)


def test_save_data_creates_missing_folders_and_keeps_cyrillic(tmp_path, sample_tracks):
    path = tmp_path / "a" / "b" / "out.json"
    cli.save_data(path, sample_tracks[:1])

    text = path.read_text(encoding="utf-8")
    assert "Династия" in text            # не \u0414...
    assert json.loads(text) == sample_tracks[:1]


# ---------- «бесконечная» верхняя граница (аналог деления на ноль) ----------

def test_bpm_filter_without_upper_limit_uses_infinity(sample_tracks):
    args = cli.parse_args(["-i", "x.json", "--min-bpm", "130"])
    (bpm_filter,) = cli.build_filters(args)

    assert bpm_filter.__name__ == "bpm_filter(130-inf)"
    assert len(bpm_filter(sample_tracks)) == 3   # 130, 140, 150


def test_build_filters_returns_empty_list_when_no_filter_args():
    assert cli.build_filters(cli.parse_args(["-i", "x.json"])) == []
