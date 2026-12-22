# Плагины парсеров / Parser plugins

[Русский](#русский) · [English](#english)

## Русский

> ⚠️ **Экспериментально.** Парсеры экспортов Claude и ChatGPT покрыты только базовыми тестами на небольших примерах и не проверялись на реальных выгрузках. Они читают локальные файлы и не обращаются к API.

### Встроенные плагины

| Имя | Формат |
| --- | --- |
| `builtin_json` | JSON-логи Google AI Studio |
| `builtin_text` | Текстовые логи Arena AI, очищенные TXT/MD |
| `claude` | Экспорт чата Claude (JSON): один диалог |
| `chatgpt` | `conversations.json` из ChatGPT: только первый диалог в файле |

### Свой плагин

Плагин — файл `*.py` с функцией `get_plugin()`. Файлы, имя которых начинается с `_`, пропускаются.

```python
import json
from pathlib import Path

from studiologhelper.core.models import ChatLog, Message


class MyPlugin:
    name = "my_format"
    description = "My chat export"
    extensions = [".json"]

    def can_parse(self, path: Path, head: str) -> bool:
        # head — первые 8192 символа файла
        return '"my_format"' in head

    def parse(self, path: Path, text_options=None) -> ChatLog:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        messages = [Message(role=m["role"], text=m["text"]) for m in data["items"]]
        return ChatLog(path=str(path), title=Path(path).stem, source_format="json", messages=messages)


def get_plugin():
    return MyPlugin()
```

`role` — `"user"` или `"model"`. Встроенные плагины проверяются первыми; используется первый, чей `can_parse` вернул `True`.

Положите файл в папку `plugins`. Она общая для GUI и CLI и создаётся при первом разборе файла:

- Windows: `%APPDATA%\ArenaTools\StudioLogHelper\plugins`
- Linux: `~/.local/share/ArenaTools/StudioLogHelper/plugins`
- macOS: `~/Library/Application Support/ArenaTools/StudioLogHelper/plugins`

### Безопасность

Сторонние плагины выполняются с правами текущего пользователя. Отключить их можно так:

- `python app.py --safe-mode`
- `python cli.py --safe-mode export …` — флаг указывается перед командой
- переменная окружения `SLH_SAFE_MODE=1`

`--disable-plugins` — синоним `--safe-mode`. Встроенные плагины продолжают работать. Список загруженных плагинов — в расширенном режиме: **Проект и категории → Plugins & Security…**

## English

> ⚠️ **Experimental.** The Claude and ChatGPT export parsers have only basic tests on small samples and have not been checked against real exports. They read local files and do not call any API.

### Built-in plugins

| Name | Format |
| --- | --- |
| `builtin_json` | Google AI Studio JSON logs |
| `builtin_text` | Arena AI text logs, cleaned TXT/MD |
| `claude` | Claude chat export (JSON): a single conversation |
| `chatgpt` | ChatGPT `conversations.json`: only the first conversation in the file |

### Writing a plugin

A plugin is a `*.py` file with a `get_plugin()` function; see the example above. Files whose names start with `_` are skipped. `role` is `"user"` or `"model"`. Built-in plugins are checked first, and the first one whose `can_parse` returns `True` is used.

Put the file in the `plugins` folder. It is shared by the GUI and CLI and created the first time a file is parsed:

- Windows: `%APPDATA%\ArenaTools\StudioLogHelper\plugins`
- Linux: `~/.local/share/ArenaTools/StudioLogHelper/plugins`
- macOS: `~/Library/Application Support/ArenaTools/StudioLogHelper/plugins`

### Security

Third-party plugins run with the current user's privileges. To disable them:

- `python app.py --safe-mode`
- `python cli.py --safe-mode export …` — the flag goes before the command
- environment variable `SLH_SAFE_MODE=1`

`--disable-plugins` is an alias for `--safe-mode`. Built-in plugins keep working. Loaded plugins are listed in Advanced mode under **Project → Plugins & Security…**
