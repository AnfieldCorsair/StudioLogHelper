# -*- coding: utf-8 -*-
"""Регрессии: Ctrl+↑/↓ в «Книге», даты создания в проекте, единая папка плагинов."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

pytest.importorskip("PyQt6.QtWidgets")

from PyQt6.QtCore import QCoreApplication, QStandardPaths, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QLineEdit, QTabWidget

from studiologhelper.core.models import ChatLog, Message
from studiologhelper.core.project import Project
from studiologhelper.ui.controllers import ProjectController
from studiologhelper.ui.controllers import project_controller as pc_module
from studiologhelper.ui.widgets import ReaderView
from studiologhelper.utils.paths import get_plugins_dir


class DictSettings(dict):
    def value(self, key, default=None):
        return self.get(key, default)

    def setValue(self, key, val):
        self[key] = val


@pytest.fixture
def clock(monkeypatch):
    """Управляемое время контроллера."""
    now = {"t": "2026-01-01T10:00:00"}
    monkeypatch.setattr(pc_module, "_now_iso", lambda: now["t"])
    return now


def _chat(path, n=5):
    return ChatLog(path=str(path), title="chat", messages=[
        Message(role="user" if i % 2 == 0 else "model", text=f"block {i + 1}") for i in range(n)
    ])


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def test_ctrl_up_down_moves_between_blocks_only_when_reader_visible():
    tabs = QTabWidget()
    reader = ReaderView(DictSettings(), ProjectController(DictSettings()), lambda k, **kw: k)
    other = QLineEdit()
    tabs.addTab(reader, "book")
    tabs.addTab(other, "other")
    tabs.show()
    tabs.activateWindow()
    reader.set_chat(_chat("a.json"))
    QApplication.processEvents()

    def press(widget, key):
        widget.setFocus()
        QTest.keyClick(widget, key, Qt.KeyboardModifier.ControlModifier)
        QApplication.processEvents()

    press(reader.browser, Qt.Key.Key_Down)
    press(reader.browser, Qt.Key.Key_Down)
    assert reader._current_block_num == 3
    press(reader.browser, Qt.Key.Key_Up)
    assert reader._current_block_num == 2

    tabs.setCurrentWidget(other)
    press(other, Qt.Key.Key_Down)
    assert reader._current_block_num == 2
    tabs.close()


def test_created_at_survives_saves_and_reload(tmp_path, clock):
    chat = _chat(tmp_path / "a.json")
    path = tmp_path / "p.slh.json"
    ctrl = ProjectController(DictSettings())
    ctrl.add_bookmark(chat.path, 1, "user")
    ctrl.add_highlight(chat.path, 2, "block")
    ctrl.save_project(path, [chat])

    clock["t"] = "2026-02-02T10:00:00"
    ctrl.save_project(path, [chat])

    # Новый запуск: проект открыт с диска, сохранён вручную и автосохранением
    clock["t"] = "2026-03-03T10:00:00"
    ctrl = ProjectController(DictSettings())
    ctrl.load_project(path)
    ctrl.save_project(path, [chat])
    ctrl.create_project_snapshot().save(path)

    data = _load(path)
    entry = data["files"][0]
    first = "2026-01-01T10:00:00"
    assert data["created_at"] == first
    assert entry["bookmarks"][0]["created_at"] == first
    assert entry["highlights"][0]["created_at"] == first
    assert data["updated_at"] != first


def test_new_project_file_gets_its_own_created_at(tmp_path, clock):
    chat = _chat(tmp_path / "a.json")
    ctrl = ProjectController(DictSettings())
    ctrl.save_project(tmp_path / "one.slh.json", [chat])
    clock["t"] = "2026-02-02T10:00:00"
    ctrl.save_project(tmp_path / "two.slh.json", [chat])
    assert Project.load(tmp_path / "one.slh.json").created_at == "2026-01-01T10:00:00"
    assert Project.load(tmp_path / "two.slh.json").created_at == "2026-02-02T10:00:00"


def test_legacy_bookmark_without_date_is_dated_once(tmp_path, clock):
    chat = _chat(tmp_path / "a.json")
    ctrl = ProjectController(DictSettings())
    ctrl.chat_bookmarks[chat.path] = [{"id": "x", "block_num": 1}]
    ctrl.save_project(tmp_path / "p.slh.json", [chat])
    clock["t"] = "2026-02-02T10:00:00"
    ctrl.save_project(tmp_path / "p.slh.json", [chat])
    assert _load(tmp_path / "p.slh.json")["files"][0]["bookmarks"][0]["created_at"] == "2026-01-01T10:00:00"


def test_plugins_dir_is_same_for_gui_and_cli():
    old = QCoreApplication.organizationName(), QCoreApplication.applicationName()
    cli_dir = get_plugins_dir()
    try:
        QCoreApplication.setOrganizationName("ArenaTools")
        QCoreApplication.setApplicationName("StudioLogHelper")
        gui_data = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
        assert get_plugins_dir() == cli_dir == Path(gui_data) / "plugins"
    finally:
        QCoreApplication.setOrganizationName(old[0])
        QCoreApplication.setApplicationName(old[1])
