# Отчёт к ЛР 10 (вариант 11, Closure_5, Музыкальная библиотека)

## git log --graph --oneline --all
```
* 5fe6211 docs: добавление README с примерами запуска и описанием аргументов
*   0bc6160 chore: слияние ветки CLI в main
|\  
| * 1c6589a feat: добавление скрипта с примерами использования
| * dc17d8c feat: добавление CLI интерфейса с argparse и обработкой ошибок
| * 59dbe0f chore: добавление примера входных данных
|/  
*   95b6838 chore: слияние ветки рефакторинга в main
|\  
| * 360e5ab test: добавление дымовых тестов для фабрик, декораторов, анализатора и конвейера
| * 086da3f refactor: разбиение кода ЛР8 на модульный пакет
|/  
* 345e7de chore: инициализация проекта, добавление gitignore, лицензии и требований
```

## Тесты
```
test_call_applies_filter_and_updates_history (test_analyzers.TestPlaylist.test_call_applies_filter_and_updates_history) ... ok
test_call_returns_self_and_chains (test_analyzers.TestPlaylist.test_call_returns_self_and_chains) ... ok
test_compute_stats (test_analyzers.TestPlaylist.test_compute_stats) ... ok
test_compute_stats_empty (test_analyzers.TestPlaylist.test_compute_stats_empty) ... ok
test_history_returns_copy (test_analyzers.TestPlaylist.test_history_returns_copy) ... ok
test_len (test_analyzers.TestPlaylist.test_len) ... ok
test_source_list_is_not_changed (test_analyzers.TestPlaylist.test_source_list_is_not_changed) ... ok
test_str_empty (test_analyzers.TestPlaylist.test_str_empty) ... ok
test_str_is_readable (test_analyzers.TestPlaylist.test_str_is_readable) ... ok
test_counters_are_independent (test_decorators.TestCountCalls.test_counters_are_independent) ... ok
test_counts_calls (test_decorators.TestCountCalls.test_counts_calls) ... ok
test_metadata_preserved (test_decorators.TestCountCalls.test_metadata_preserved) ... ok
test_kwargs_and_strings (test_decorators.TestLogCalls.test_kwargs_and_strings) ... ok
test_metadata_preserved (test_decorators.TestLogCalls.test_metadata_preserved) ... ok
test_output_and_result (test_decorators.TestLogCalls.test_output_and_result) ... ok
test_metadata_preserved (test_decorators.TestRetry.test_metadata_preserved) ... ok
test_raises_last_exception (test_decorators.TestRetry.test_raises_last_exception) ... ok
test_succeeds_after_failures (test_decorators.TestRetry.test_succeeds_after_failures) ... ok
test_bpm_filter_range (test_factories.TestFactories.test_bpm_filter_range) ... ok
test_duration_filter_includes_boundary (test_factories.TestFactories.test_duration_filter_includes_boundary) ... ok
test_empty_input (test_factories.TestFactories.test_empty_input) ... ok
test_filter_name (test_factories.TestFactories.test_filter_name) ... ok
test_genre_filter (test_factories.TestFactories.test_genre_filter) ... ok
test_genre_filters_are_independent (test_factories.TestFactories.test_genre_filters_are_independent) ... ok
test_pipeline_applies_left_to_right (test_factories.TestFactories.test_pipeline_applies_left_to_right) ... ok
test_pipeline_combines_filters (test_factories.TestFactories.test_pipeline_combines_filters) ... ok
test_iter_returns_filters (test_pipeline.TestMusicPipeline.test_iter_returns_filters) ... ok
test_len (test_pipeline.TestMusicPipeline.test_len) ... ok
test_process_empty_data (test_pipeline.TestMusicPipeline.test_process_empty_data) ... ok
test_process_keeps_order (test_pipeline.TestMusicPipeline.test_process_keeps_order) ... ok
test_process_logs_each_step (test_pipeline.TestMusicPipeline.test_process_logs_each_step) ... ok
test_process_result (test_pipeline.TestMusicPipeline.test_process_result) ... ok

----------------------------------------------------------------------
Ran 32 tests in 0.001s

OK
```

## Негативные сценарии
```
$ python main.py -i data/input.json -o data/output.json
Предупреждение: Фильтры не заданы — возвращаю исходные данные
Готово: сохранено 8 треков в data/output.json
код выхода: 0

$ python main.py -i missing.json
Ошибка: Файл не найден: missing.json
код выхода: 1

$ python main.py -i data/
Ошибка: Указана папка, а не файл: data
код выхода: 1

$ python main.py -i /tmp/empty.json
Предупреждение: файл пустой: /tmp/empty.json. Продолжаю с пустыми данными
Предупреждение: Фильтры не заданы — возвращаю исходные данные
Готово: сохранено 0 треков в data/output.json
код выхода: 0

$ python main.py -i /tmp/broken.json
Ошибка: Неверный формат файла /tmp/broken.json: некорректный JSON (строка 1, столбец 3): Expecting property name enclosed in double quotes
код выхода: 3

$ python main.py -i data/input.json -o /root/out.json
Предупреждение: Фильтры не заданы — возвращаю исходные данные
Ошибка: Не удалось записать файл /root/out.json: Permission denied
код выхода: 2

```

## Фрагмент data/app.log
```
[2026-12-14 13:33:36][INFO] Аргументы: {'input': '/tmp/broken.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_duration': None, 'min_bpm': None, 'max_bpm': None}
[2026-12-14 13:33:36][ERROR] Неверный формат файла /tmp/broken.json: некорректный JSON (строка 1, столбец 3): Expecting property name enclosed in double quotes
[2026-12-14 13:33:36][ERROR] Завершение работы с кодом 3
[2026-12-14 13:33:36][INFO] Запуск music-cli версии 1.0.0
[2026-12-14 13:33:36][INFO] Режим: process
[2026-12-14 13:33:36][INFO] Аргументы: {'input': 'data/input.json', 'output': '/root/out.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_duration': None, 'min_bpm': None, 'max_bpm': None}
[2026-12-14 13:33:36][INFO] Загружен файл: data/input.json (8 записей)
[2026-12-14 13:33:36][WARNING] Фильтры не заданы — возвращаю исходные данные
[2026-12-14 13:33:36][ERROR] Не удалось записать файл /root/out.json: Permission denied
[2026-12-14 13:33:36][ERROR] Завершение работы с кодом 2
```
