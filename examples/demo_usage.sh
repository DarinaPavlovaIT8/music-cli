#!/usr/bin/env bash
# Примеры запуска music-cli Можно запускать из любой папки
set -u
cd "$(dirname "$0")/.." || exit 1
PYTHON="${PYTHON:-python3}"

echo "== 1. Справка =="
"$PYTHON" main.py --help

echo
echo "== 2. process: только pop, подробный вывод =="
"$PYTHON" main.py -i data/input.json -o data/output.json --mode process --genre pop -v

echo
echo "== 3. process: до 200 секунд, BPM 100-130 =="
"$PYTHON" main.py -i data/input.json --mode process --max-duration 200 --min-bpm 100 --max-bpm 130

echo
echo "== 4. analyze: рок с BPM от 135 =="
"$PYTHON" main.py -i data/input.json --mode analyze --genre rock --min-bpm 135

echo
echo "== 5. stats: статистика =="
"$PYTHON" main.py -i data/input.json --mode stats

echo
echo "== 6. Фильтры не заданы: предупреждение =="
"$PYTHON" main.py -i data/input.json --mode process

echo
echo "== 7. Ошибка: файла нет (код 1) =="
"$PYTHON" main.py -i data/missing.json
echo "код выхода: $?"
