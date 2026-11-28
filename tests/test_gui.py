"""Тесты GUI без открытия окна.

Открывать реальное окно в автотестах нельзя, поэтому проверяем то, что
работает без tkinter-виджетов: импорт модуля и логику worker-потока
(какие колбэки он планирует через root.after при успехе и при ошибке LLM).
Экземпляр CopilotGui создаётся через __new__ — __init__ с виджетами не нужен.
"""

import reqcopilot.gui as gui
from reqcopilot.llm_client import LLMError


class FakeRoot:
    def __init__(self):
        self.scheduled = []

    def after(self, delay_ms, func, *args):
        self.scheduled.append((func, args))


def make_worker(root):
    worker = gui.CopilotGui.__new__(gui.CopilotGui)
    worker._root = root
    return worker


def test_gui_module_imports():
    assert hasattr(gui, "CopilotGui")
    assert callable(gui.main)


def test_gui_accepts_only_docx_and_txt():
    assert set(gui.FILE_TYPES[0][1].split()) == {"*.docx", "*.txt"}
    for _, pattern in gui.FILE_TYPES:
        for ext in (".dock", ".pdf", ".md"):
            assert ext not in pattern


def test_worker_main_schedules_result(monkeypatch):
    monkeypatch.setattr(gui, "ask", lambda prompt: f"result-of-{prompt}")
    root = FakeRoot()
    gui.CopilotGui._worker_main(make_worker(root), "описание")
    assert len(root.scheduled) == 1
    func, args = root.scheduled[0]
    assert func.__name__ == "_show_result"
    assert args == ("result-of-описание",)


def test_worker_main_schedules_error_on_llm_failure(monkeypatch):
    def broken_ask(prompt):
        raise LLMError("Ollama недоступна")

    monkeypatch.setattr(gui, "ask", broken_ask)
    root = FakeRoot()
    gui.CopilotGui._worker_main(make_worker(root), "описание")
    assert len(root.scheduled) == 1
    func, args = root.scheduled[0]
    assert func.__name__ == "_show_error"
    assert args == ("Ollama недоступна",)
