# StudioLogHelper - Pre-Release 1.1 (PyQt6)

[![CI](https://github.com/AnfieldCorsair/StudioLogHelper/actions/workflows/ci.yml/badge.svg)](https://github.com/AnfieldCorsair/StudioLogHelper/actions/workflows/ci.yml)
[![License: ApacheNC-1.0](https://img.shields.io/badge/License-ApacheNC--1.0-red.svg)](LICENSE)

Desktop application and CLI utility for parsing, reading, searching, and exporting AI chat logs from **Google AI Studio** (including extensionless JSON files downloaded from Google Drive), **Arena AI plain-text exports**, and cleaned TXT/MD logs.

---

## Key Features

### 🎛 UI Modes: Simple / Advanced
- **Simple mode (default):** reading and search only — the Book and the Search tab, open/export buttons, theme and language. Nothing extra.
- **Advanced mode:** the full toolkit — Cards, Virtual and Source tabs, categories, tags, notes, projects, plugins, fine-grained view settings.
- The **"Mode:"** switcher sits in the top-right corner; the choice persists between sessions (`ui/mode`).

### 📖 Book Reading Mode & Typography
- **Comfortable Reading:** Formats conversations into a structured book with clean chapter headers and customizable column widths (`740px`, `920px`, `100%`).
- **Virtualized long chats:** only a window of blocks around the reading position is rendered; the rest loads on scroll and via "show more" links — 1000+ messages without freezes and with minimal memory footprint.
- **Reading Palettes:**
  - 📜 **Warm Paper (Solarized Warm):** background `#fdf6e3`, soft text `#43525a`, accent `#b58900`.
  - 🕰 **Vintage Sepia:** background `#f4ecd8`, warm text `#3c2f1f`.
  - 🌙 **Night Reading (Soft OLED):** gentle dark `#191a21`, text `#d0d3dc`.
  - ☀️ **Light** & 🌑 **Dark** modes.
- **Typography Controls:** Serif (`Georgia`, `Noto Serif`, `Merriweather`), Sans-serif, Monospace fonts; line height presets (`1.4x`, `1.7x`, `2.0x`); instant zoom `A−` / `A+`.
- **Navigation:** Block jumping with `Ctrl+Up` / `Ctrl+Down` or toolbar buttons, Table of Contents (TOC) with role badges and snippet previews.

### 🖍 Interactive Quotes & Highlighter
- Select text with the cursor and highlight with colored markers: 🟡 **Yellow**, 🟢 **Green**, 🌸 **Pink**, 🔵 **Blue**.
- Quotes keep their `(start, end)` boundaries, which are checked against the text on display; a hash of the source text is stored alongside.
- Attach custom user notes to quotes and bookmarks (`Ctrl+B`).
- Saved in `.slh.json` project metadata; the bookmarks dialog copies a Markdown digest to the clipboard in one click.

### 🔎 Search: Opened Chats and Indexed Folders
- **Indexed folders** (also the CLI `search` command): SQLite FTS5 (BM25). Finds exact words and `"exact phrases"`; without phrases, the last word also matches as a prefix. Stemming is not applied here.
- **Opened chats:** exact match + stemming + character n-grams; `"exact phrases"` and `prefix*` are supported.
- **Morphological Stemmer (RU/EN), opened chats:** matches inflected word forms (searching for `cooking` finds `cook`, `cooked`, `cooks`; Russian `сковородка` finds `сковорода`, `сковороду`, `сковороде`).
- **Local N-grams, opened chats:** refine ranking without external AI dependencies. A typo is only found when the query is very close to the whole message, so do not rely on typo correction.
- **Asynchronous Non-blocking Worker:** Background query execution with real-time cancellation of obsolete searches and input debouncing.

### 🗃 Hierarchical Categories & Non-blocking Auto-save
- **Nested Categories:** Support for subcategories such as `Work/Research/Gemini`, `Work/Code`, `Personal/Notes` with subtree filtering.
- **Atomic Background Auto-save (`SaveProjectWorker`):** Truly non-blocking debounced saving in a separate thread via temporary files and `fsync` with automatic `.bak` backups. Works once the project has been saved to a file.
- **Project Portability:** Relative paths (`rel_path`) let you move a project to another computer when the logs are inside the project file's folder. Files outside it are stored by absolute path only.
- **Undo / Redo:** Up to 50 steps for categories, tags, and file notes (`Ctrl+Z` / `Ctrl+Y`).

### 🛡 Security & Plugins
- **HTML Sanitization:** Built-in XSS protection, entity decoding, and stripping of dangerous tags and `javascript:` protocols.
- **Safe External Links:** Automatic injection of `rel="noopener noreferrer"`.
- **Plugin Safe Mode:** Safe mode flag `--safe-mode` / `--disable-plugins` in GUI and CLI to prevent loading arbitrary third-party code. In the CLI, put the flag before the command. See [docs/PLUGIN_BETA.md](docs/PLUGIN_BETA.md).

### ⚙️ Engineering: CI & Benchmarks
- **GitHub Actions CI:** tests on Linux (Python 3.10–3.13), Windows, and macOS, headless Qt, ruff lint, and benchmark gates.
- **Benchmark gates:** `bench/bench.py` measures hot paths (stemming, search, parsing); `bench/check_gates.py` exits with an error on performance regressions (golden values in `bench/golden.json`).
- **2026-11 optimizations:** search is 4–7× faster, text log parsing ~6× — details in [REFACTORING.md](REFACTORING.md) (in Russian). Release history: [CHANGELOG.md](CHANGELOG.md).

---

## Installation & Running

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python app.py
# or
python -m studiologhelper.ui.app
```

Install as a package:

```bash
pip install .
studiologhelper
# or CLI
slh --help
```

### CLI Usage:

```bash
python cli.py export path/to/log -f txt -o out/
python cli.py index path/to/folder
python cli.py search "query" --in answers --limit 10
python cli.py stats
python cli.py --safe-mode export path/to/log -f md -o out/
```

- `export` formats: `txt`, `html`, `md`, `json`, `jsonl`. Without `-o`, files are only parsed and summarized, not written.
- `search` needs an index: run `index` first. `stats` shows the index size and location.
- All options: `python cli.py export --help` (same for `index`, `search`, `stats`).

### Tests & Benchmarks

```bash
pip install ".[test]"
pytest
python bench/check_gates.py
```

## Hotkeys

- `Ctrl+O` — Open files
- `Ctrl+Shift+O` — Open folder
- `Ctrl+E` — Export current chat
- `Ctrl+Shift+E` — Export all chats
- `Ctrl+B` — Toggle bookmark / Highlight quote
- `Ctrl+F` — Find in text (Book tab) or open the Search tab
- `Ctrl+K` — Quick search across open chats
- `Ctrl+1..5` — Switch tabs (Cards, Virtual, Reader, Source, Search); only `Ctrl+3` and `Ctrl+5` work in Simple mode
- `Ctrl+Up` / `Ctrl+Down` — Previous / next block in the Book
- `Ctrl+=` / `Ctrl+-` / `Ctrl+0` — Zoom
- `Ctrl+Z` / `Ctrl+Y` — Undo / Redo
- `F5` — Refresh the current tab

## License

[Apache + NO CLAUDE License (`ApacheNC-1.0`)](LICENSE), SPDX: `LicenseRef-ApacheNC-1.0`. Based on [apache-no-claude](https://github.com/PolyWorldModel/apache-no-claude).

- **Everyone except Anthropic** may use, modify, distribute, and sell this project, provided the copyright notice, the license text, and Section 2 are preserved.
- **Anthropic, PBC gets no rights at all.** This covers its affiliates, people acting on its behalf, and its crawlers, models, products, and training or evaluation pipelines. Text and data mining rights are reserved.
- **Do not pass it on to Anthropic:** licensees may not sublicense, sell, or knowingly provide this project or its derivatives to an excluded party. Publishing in a public repository is allowed.
- **Independent users** may work with the project using any tools they choose, but this grants Anthropic no rights.

This is a source-available license: it is neither OSI-approved open source nor the Apache License 2.0. Versions previously published under Apache-2.0 remain available under those terms. Dependencies keep their own licenses. The [LICENSE](LICENSE) text prevails over this summary.
