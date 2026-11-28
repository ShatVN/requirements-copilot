import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext

from reqcopilot.documents import DocumentError, read_document
from reqcopilot.llm_client import LLMError, ask
from reqcopilot.templates import TemplateError, load as load_template

WINDOW_TITLE = "Requirements Copilot"
REVIEW_TITLE = "Проверка корректности требований"
GENERATE_TITLE = "Генерация постановки"
REVIEW_BUTTON = "Выбрать файл требований для проверки"
GENERATE_BUTTON = "Выбрать файл требований для постановки задачи"
SAVE_BUTTON = "Сохранить результат"
FILE_TYPES = [
    ("Документы Word и текст", "*.docx *.txt"),
    ("Документы Word", "*.docx"),
    ("Текстовые файлы", "*.txt"),
    ("Все файлы", "*.*"),
]
BUSY_TEXT = "Модель думает (на CPU до 3 минут), окно можно свернуть..."
ERROR_TITLE = "Ошибка"
DONE_TITLE = "Готово"
DONE_TEXT = "Результат сохранён"


class CopilotGui:
    def __init__(self, root: tk.Tk):
        self._root = root
        self._worker: threading.Thread | None = None
        root.title(WINDOW_TITLE)
        root.geometry("900x650")
        self._build_review_section()
        self._build_generate_section()
        self._build_output_area()

    def _build_review_section(self) -> None:
        frame = tk.Frame(self._root)
        frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        tk.Label(frame, text=REVIEW_TITLE, font=("TkDefaultFont", 11, "bold")).pack(anchor="w")
        self._review_button = tk.Button(
            frame, text=REVIEW_BUTTON, command=self._on_review
        )
        self._review_button.pack(anchor="w", pady=5)

    def _build_generate_section(self) -> None:
        frame = tk.Frame(self._root)
        frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(frame, text=GENERATE_TITLE, font=("TkDefaultFont", 11, "bold")).pack(anchor="w")
        self._generate_button = tk.Button(
            frame, text=GENERATE_BUTTON, command=self._on_generate
        )
        self._generate_button.pack(anchor="w", pady=5)

    def _build_output_area(self) -> None:
        frame = tk.Frame(self._root)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))
        tk.Label(frame, text="Результат").pack(anchor="w")
        self._output = scrolledtext.ScrolledText(frame)
        self._output.pack(fill=tk.BOTH, expand=True)
        self._save_button = tk.Button(
            frame, text=SAVE_BUTTON, command=self._on_save, state=tk.DISABLED
        )
        self._save_button.pack(anchor="e", pady=5)

    def _on_review(self) -> None:
        path = filedialog.askopenfilename(
            title=REVIEW_TITLE,
            filetypes=FILE_TYPES,
        )
        if not path:
            return
        try:
            document = read_document(path)
            prompt = load_template("review").format(document=document)
        except DocumentError as exc:
            messagebox.showerror(ERROR_TITLE, str(exc))
            return
        except (OSError, UnicodeDecodeError) as exc:
            messagebox.showerror(ERROR_TITLE, f"Не удалось прочитать файл: {exc}")
            return
        except TemplateError as exc:
            messagebox.showerror(ERROR_TITLE, str(exc))
            return
        self._run_in_background(prompt)

    def _on_generate(self) -> None:
        path = filedialog.askopenfilename(
            title=GENERATE_TITLE,
            filetypes=FILE_TYPES,
        )
        if not path:
            return
        try:
            description = read_document(path)
            prompt = load_template("generate").format(description=description)
        except DocumentError as exc:
            messagebox.showerror(ERROR_TITLE, str(exc))
            return
        except (OSError, UnicodeDecodeError) as exc:
            messagebox.showerror(ERROR_TITLE, f"Не удалось прочитать файл: {exc}")
            return
        except TemplateError as exc:
            messagebox.showerror(ERROR_TITLE, str(exc))
            return
        self._run_in_background(prompt)

    def _run_in_background(self, prompt: str) -> None:
        if self._worker and self._worker.is_alive():
            messagebox.showwarning(WINDOW_TITLE, "Дождитесь завершения текущего запроса")
            return
        self._set_busy(True)
        self._output.delete("1.0", "end")
        self._output.insert("end", BUSY_TEXT)
        self._worker = threading.Thread(target=self._worker_main, args=(prompt,), daemon=True)
        self._worker.start()

    def _worker_main(self, prompt: str) -> None:
        try:
            result = ask(prompt)
        except LLMError as exc:
            self._root.after(0, self._show_error, str(exc))
            return
        self._root.after(0, self._show_result, result)

    def _show_result(self, result: str) -> None:
        self._output.delete("1.0", "end")
        self._output.insert("end", result)
        self._save_button.config(state=tk.NORMAL)
        self._set_busy(False)

    def _show_error(self, message: str) -> None:
        self._output.delete("1.0", "end")
        self._output.insert("end", f"Ошибка: {message}")
        self._set_busy(False)
        messagebox.showerror(ERROR_TITLE, message)

    def _set_busy(self, busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        self._review_button.config(state=state)
        self._generate_button.config(state=state)
        self._root.title(f"{WINDOW_TITLE} — работает..." if busy else WINDOW_TITLE)

    def _on_save(self) -> None:
        result = self._output.get("1.0", "end-1c").strip()
        if not result or result == BUSY_TEXT or result.startswith("Ошибка:"):
            messagebox.showwarning(WINDOW_TITLE, "Пока нечего сохранять")
            return
        path = filedialog.asksaveasfilename(
            title=SAVE_BUTTON,
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("Текстовый файл", "*.txt"), ("Все файлы", "*.*")],
            initialfile="reqcopilot_result.md",
        )
        if not path:
            return
        Path(path).write_text(result, encoding="utf-8")
        messagebox.showinfo(DONE_TITLE, DONE_TEXT)


def main() -> None:
    root = tk.Tk()
    CopilotGui(root)
    root.mainloop()


if __name__ == "__main__":
    main()
