# StudioLogHelper project file (`.slh.json`)

A project file does not contain the logs themselves. It stores links to them and how your work is organized: categories, tags, notes, bookmarks, and quotes.

Default extension: `.slh.json`. Current schema: `studiologhelper.project.v2`.

## Example

```jsonc
{
  "app": "StudioLogHelper",
  "schema": "studiologhelper.project.v2",
  "created_at": "2026-11-05T12:00:00",
  "updated_at": "2026-11-05T12:30:00",
  "project": {
    "name": "Novel X — log processing",
    "path": "D:/work/novel-x/project.slh.json"
  },
  "categories": [
    "Model answers",
    "Raw",
    "Raw/Google Drive JSON"
  ],
  "files": [
    {
      "path": "D:/work/novel-x/raw/01",
      "rel_path": "raw/01",
      "category": "Raw/Google Drive JSON",
      "note": "File without extension, downloaded from Google Drive",
      "tags": ["novel-x", "raw"],
      "derived_from": "",
      "title": "01",
      "model": "gemini-2.5-pro",
      "source_format": "json",
      "messages": 42,
      "bookmarks": [
        {
          "id": "09a78177-9a92-4f31-b01c-c4572d55922e",
          "block_num": 1,
          "line": 0,
          "role": "user",
          "title": "01",
          "note": "Chapter start",
          "snippet": "…",
          "created_at": "2026-11-05T12:30:00"
        }
      ],
      "highlights": [
        {
          "id": "95e8c176-c5db-4aa0-8ef6-2a8f20b5f764",
          "block_num": 2,
          "start": 4,
          "end": 14,
          "quote": "key phrase",
          "color": "yellow",
          "note": "Use in the finale",
          "source_text_hash": "0123456789abcdef",
          "created_at": "2026-11-05T12:30:00"
        }
      ]
    },
    {
      "path": "D:/exports/01_answers.txt",
      "rel_path": "",
      "category": "Model answers",
      "note": "Model answers only",
      "tags": ["novel-x", "answers"],
      "derived_from": "D:/work/novel-x/raw/01",
      "title": "01_answers",
      "model": "",
      "source_format": "text",
      "messages": 21,
      "bookmarks": [],
      "highlights": []
    }
  ],
  "parser": {}
}
```

## Fields

| Field | Description |
| --- | --- |
| `created_at`, `updated_at` | Creation and save time. The app currently refreshes `created_at` on every save. The same applies to `created_at` of bookmarks and quotes. |
| `categories` | List of categories. Use `/` for nesting; filtering by a parent includes nested categories. |
| `files[].path` | Absolute path to the log. |
| `files[].rel_path` | Path relative to the project folder. Empty if the log is outside it. If the file at `rel_path` exists, it is used instead of `path`. |
| `files[].derived_from` | Path to the source file. Kept if already present in the project, but it cannot be set in the UI yet. |
| `files[].source_format` | `json` or `text`. |
| `files[].bookmarks` | Block bookmarks: `block_num`, note, start of the text. |
| `files[].highlights` | Quotes: block, `start` / `end` boundaries, text, note, source text hash. `color`: `yellow`, `green`, `pink`, `blue`. |
| `parser` | Reserved. The app writes an empty object; text log separators are kept in the application settings. |

Theme, language, mode, and other interface settings are not part of the project: they are kept in the application settings.

## Saving

- Writes are atomic: temporary file, `fsync`, then replace. The previous version is kept next to it as `*.slh.json.bak`.
- After the first save, changes to categories, tags, notes, bookmarks, and quotes are saved automatically.
- To move a project to another computer, keep the logs in the project folder or its subfolders and copy the whole folder.

## Old projects (v1)

`studiologhelper.project.v1` files can be opened. When saved, they are written as v2; the `ui`, `prompts`, and `answers` fields and the contents of `parser` are not kept.

## Typical workflow

1. Set **Mode** in the top-right corner to **Advanced**: the project menu is hidden in Simple mode.
2. Create a project: **Project → New project…**
3. Open the raw Google Drive files (no extension needed).
4. Create a category, for example `Raw/Google Drive JSON`, and assign it to the files. Category, tags, and note apply to the current file.
5. Export model answers only to a separate folder: **Export all…** (`Ctrl+Shift+E`).
6. Open the generated TXT files and assign them the `Model answers` category.
7. Save the project: **Project → Save project…**.

## Plans

- setting `derived_from` in the UI;
- `export_profile` — the profile that created a file;
- `batch_id` — grouping files into one processing batch.
