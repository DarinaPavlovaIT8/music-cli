"""Граничные случаи и обработка исключений (ЛР 12, часть 4)."""

import pytest

import main as cli
from musiccli.analyzers import Playlist, compute_stats
from musiccli.factories import create_bpm_filter

BASE = {"title": "A", "artist": "B", "genre": "pop", "duration": 100, "bpm": 100}


# Тип 1: пустые входные данные
def test_stats_of_empty_playlist_has_placeholders():
    stats = compute_stats(Playlist([]))
    assert stats["Количество треков"] == "0"
    assert stats["Диапазон BPM"] == "нет данных"


# Тип 2: ни один элемент не проходит фильтр
def test_result_is_empty_when_no_track_passes_filter(sample_tracks):
    assert create_bpm_filter(1000, 2000)(sample_tracks) == []


# Тип 3: несуществующий файл
def test_load_data_raises_for_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        cli.load_data(tmp_path / "missing.json")


# Тип 4: невалидный формат данных
@pytest.mark.parametrize("raw, message", [
    ({"title": "A"}, "списком"),
    ([{"title": "A"}], "нет поля 'artist'"),
    ([{**BASE, "duration": "100"}], "неверный тип"),
], ids=["root-not-list", "missing-field", "wrong-type"])
def test_validate_tracks_rejects_invalid_structure(raw, message):
    with pytest.raises(cli.DataFormatError, match=message):
        cli.validate_tracks(raw)
