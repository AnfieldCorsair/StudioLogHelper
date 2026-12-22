# StudioLogHelper — архитектура и история рефакторинга

Рабочее название рефакторинга — «2.0»; версия пакета указана в `pyproject.toml`.
Разделы «Раунд …» — история: числа в них относятся к моменту записи.

## Что изменено

- **PySide6 → PyQt6**: совместимость с тестами (pytest-qt), кроссплатформа Windows/Linux. PyQt6 распространяется под GPL v3 или коммерческой лицензией — это важно учитывать при распространении сборок.
- **Монолит 2400 строк app.py → модули**: `ui/main_window.py`, `ui/widgets/`, `ui/dialogs/`, `ui/themes.py`
- **Монолит core.py → `core/parsers/`, `core/exporters/`, `core/markdown.py`, `core/scanner.py`, `core/models.py`**
- **i18n глобальный → класс Translator** без глобального состояния, можно мокать.
- **Кроссплатформенные пути** через `QStandardPaths` + fallback XDG/AppData
- **Оптимизации**:
  - `orjson` опционально — 3-5x быстрее JSON
  - Regex precompile кэш
  - Single-pass encoding detection вместо 4 декодирований
  - Scanner с защитой от symlink loop, skip binary по расширению + magic bytes
  - Indexer: batch transactions (50 файлов в одной транзакции = 10x быстрее), ThreadPool для CPU-bound парсинга
  - UI: воркер QThread для загрузки, чтобы GUI не фризил; cached QSS; lazy batch rendering kept + улучшен
  - `reveal_in_file_manager()` — единая функция для Win/Linux/mac

## Запуск

```bash
pip install -r requirements.txt
python app.py
# или
python -m studiologhelper.ui.app

# CLI
python cli.py export path/to/log -f txt -o out/
python cli.py index folder/
python cli.py search "query"
python cli.py stats
```

## Структура

```
app.py, cli.py — точки входа GUI и CLI
studiologhelper/
  cli/commands.py — export, index, search, stats
  core/
    models.py — Attachment, Message, ChatLog
    markdown.py — рендер Markdown с кэшем + fallback
    scanner.py — _walk_safe + scan_folder
    security.py — санитизация HTML и URL
    settings.py — типизированные настройки (pydantic, если установлен)
    project.py — Project, закладки и цитаты, .slh.json v2
    parsers/
      base.py — TextParseOptions
      detector.py — looks_like_log
      json_parser.py — JSON (orjson, если установлен)
      streaming_json_parser.py — файлы от 30 МБ (если установлен ijson)
      text_parser.py — текстовые логи
      parser.py — top-level parse_file
    exporters/ — txt, md, html, json, jsonl, manager
    plugins/ — реестр плагинов, builtin_json, builtin_text, claude, chatgpt
  indexer/
    index.py — SearchIndex (SQLite FTS5)
    query.py — подготовка FTS5-запросов
    text_splitter.py — деление TXT на блоки
    stemmer.py — стемминг RU/EN
    memory_search.py, hybrid_search.py — поиск по открытым чатам
  i18n/translator.py — ru/en без глобального состояния
  ui/
    app.py, main_window.py, themes.py, undo.py
    controllers/ — FileListController, ProjectController
    dialogs/ — экспорт, закладки, настройки
    renderers/ — MessageRenderer
    services/ — CopyService, ExportService
    widgets/ — message_card, reader_view («Книга»), virtual_view
    workers/ — Parse, Export, Search, SaveProject (QThread)
  utils/ — paths, encoding, logger
bench/ — бенчмарки и гейты
tests/
```

## Тесты

```bash
pip install ".[test]"
pytest
# покрытие: нужен отдельный пакет pytest-cov
pytest --cov=studiologhelper
```

## Кроссплатформа checklist

- [x] Paths via QStandardPaths / XDG / AppData
- [x] reveal_in_file_manager: explorer /select, xdg-open, open -R
- [x] QFileDialog native
- [x] QSettings IniFormat on Linux
- [x] No hardcoded \ or /
- [x] All via pathlib



## Раунд оптимизации 2026-11 (рефакторинг горячих путей)

Кратко:

- **stemmer**: `@lru_cache` на `stem_word`, предкомпилированные regex, однопроходная
  токенизация — поиск `fast_search_chats` ~7x, `hybrid_search` ~4x.
- **text_parser**: наборы заголовков собираются один раз на файл, быстрые guard'ы —
  парсинг 1.6MB лога ~6x. Исправлен баг bare-заголовков (`answer`/`response`
  в теле сообщения срезали текст) + регрессионный тест.
- **SearchIndex**: один `_load_known()` вместо SELECT на файл; `kind` не перечитывается.
- **memory_search/hybrid_search**: один `lower`/`search` на кандидата, кэш dict-векторов.
- **reader_view**: кэш body-HTML блоков (не зависит от темы/шрифта), debounce 120ms,
  O(n+m) карты закладок/цитат; **virtual_view**: кэш `time_str()`.
- Бенчмарк: `bench/bench.py`; новые тесты: `tests/test_refactor_regressions.py` (65 passed).

## Раунд 2026-11 (ч.2): CI, виртуализация «Книги», режимы UI

- **GitHub Actions CI** (`.github/workflows/ci.yml`; сейчас этого файла в репозитории нет,
  CI не запускается): pytest-матрица Linux
  (Python 3.10–3.13) + Windows + macOS, headless Qt (`QT_QPA_PLATFORM=offscreen`,
  `tests/conftest.py` с session QApplication), lint ruff.
- **Бенчмарк-гейты**: `bench/bench.py`, `bench/check_gates.py`, `bench/golden.json` —
  скрипт завершается с ошибкой при регрессии производительности; результаты —
  в `bench/results.json`.
- **Виртуализация «Книги»**: оконный рендер блоков вокруг позиции чтения
  (`_window_bounds`), догрузка по скроллу и ссылкам «↑/↓ показать ещё»,
  переходы `jump_to_block` переносят окно; настройки `reader/window_init` (40),
  `reader/window_grow` (30). 1000+ сообщений — без фризов.
- **Режимы интерфейса**: «Простой» (по умолчанию — только Книга + Поиск) и
  «Расширенный» (все инструменты). Переключатель «Режим:» в правом верхнем углу,
  состояние в `ui/mode`. В простом режиме Reader также скрывает типографику.
- **Тесты**: 77 passed (добавлены `test_reader_virtualization.py`,
  `test_ui_modes.py`); ruff нашёл и мы починили реальный баг: `_html`
  не импортирован в `main_window._show_plugins` (краш при открытии Plugins).
- **pyproject**: `requires-python = ">=3.10"` (код использует `dataclass(slots=True)`).
