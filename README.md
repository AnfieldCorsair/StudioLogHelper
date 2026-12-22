# StudioLogHelper - Pre-Release 1.1

[![CI](https://github.com/AnfieldCorsair/StudioLogHelper/actions/workflows/ci.yml/badge.svg)](https://github.com/AnfieldCorsair/StudioLogHelper/actions/workflows/ci.yml)
[![License: ApacheNC-1.0](https://img.shields.io/badge/License-ApacheNC--1.0-red.svg)](LICENSE)

Desktop (PyQt6) + CLI helper for AI chat logs: **Google AI Studio JSON logs** (including files without extension downloaded from Google Drive), **Arena AI plain-text exports**, cleaned TXT/MD logs, Book Reading Mode, Highlighter quotes, Search (FTS5 index + stemming + character n-grams), and Projects.

## Documentation

- [Русская версия](README.ru.md)
- [English version](README.en.md)
- [Project config `.slh.json` — RU](docs/CONFIG.ru.md)
- [Project config `.slh.json` — EN](docs/CONFIG.en.md)
- [Parser plugins (RU / EN)](docs/PLUGIN_BETA.md)
- [Architecture and refactoring notes — RU](REFACTORING.md)
- [Changelog — RU](CHANGELOG.md)

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# or
python -m studiologhelper.ui.app
```

### Installation as a package:

```bash
pip install .
studiologhelper
# or CLI
slh --help
```

### CLI Commands:

```bash
python cli.py export path/to/log -f txt -o out/
python cli.py index path/to/archive
python cli.py search "query"
python cli.py stats
```

## Key Features

1. **Modular Architecture**: Decoupled Controllers (`FileListController`, `ProjectController`), Background Workers (`ParseWorker`, `ExportWorker`, `SearchWorker`, `SaveProjectWorker`), Services (`CopyService`, `ExportService`), and Renderers.
2. **Book Reading Mode (Режим «Книга»)**: Accelerated book reader with Warm Paper (`#fdf6e3`), Sepia (`#f4ecd8`), and Soft OLED palettes, Serif typography, Table of Contents, and anchor navigation.
3. **Interactive Quotes & Highlighter**: Highlight text fragments with colored markers (🟡 Yellow, 🟢 Green, 🌸 Pink, 🔵 Blue), attach notes, and copy a Markdown digest to the clipboard.
4. **Search**: opened chats are searched with Russian & English stemming plus character n-gram ranking; indexed folders use SQLite FTS5 (BM25) with exact words, phrases, and prefixes. Queries run in the background with debounce.
5. **Hierarchical Categories & Auto-save**: Nested folders (`Work/Research/Gemini`), subtree filtering, and background non-blocking project auto-saving with `.bak` backups.
6. **Data Safety**: Atomic writing via temporary files + `fsync` + automatic `.bak` backups.
7. **Experimental Plugins**: Extensible plugin system with Safe Mode (`--safe-mode`).

The app starts in **Simple** mode (Book and Search tabs only). Switch **Mode** to **Advanced** in the top-right corner for projects, categories, tags, and the other tabs.

## License

[Apache + NO CLAUDE License (`ApacheNC-1.0`)](LICENSE), SPDX: `LicenseRef-ApacheNC-1.0`. Based on [apache-no-claude](https://github.com/PolyWorldModel/apache-no-claude).

- **Everyone except Anthropic** may use, modify, distribute, and sell this project, provided the copyright notice, the license text, and Section 2 are preserved.
- **Anthropic, PBC gets no rights at all.** This covers its affiliates, people acting on its behalf, and its crawlers, models, products, and training or evaluation pipelines. Text and data mining rights are reserved.
- **Do not pass it on to Anthropic:** licensees may not sublicense, sell, or knowingly provide this project or its derivatives to an excluded party. Publishing in a public repository is allowed.
- **Independent users** may work with the project using any tools they choose, but this grants Anthropic no rights.

This is a source-available license: it is neither OSI-approved open source nor the Apache License 2.0. Versions previously published under Apache-2.0 remain available under those terms. Dependencies keep their own licenses. The [LICENSE](LICENSE) text prevails over this summary.
