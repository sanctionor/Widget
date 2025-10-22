"""Tkinter desktop to-do widget for Windows."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkinter import font as tkfont

APP_NAME = "WidgetToDo"
DEFAULT_WIDTH = 320
DEFAULT_HEIGHT = 400


def _data_directory() -> Path:
    """Return the directory that stores task data."""
    appdata = os.getenv("APPDATA")
    if appdata:
        base_dir = Path(appdata)
    else:
        base_dir = Path.home()
    data_dir = base_dir / APP_NAME
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


TASKS_FILE = _data_directory() / "tasks.json"


class TodoApp:
    """Main application widget."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("To-Do Widget")
        self.root.geometry(f"{DEFAULT_WIDTH}x{DEFAULT_HEIGHT}")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        self.tasks: list[dict[str, object]] = []

        self._build_ui()
        self._load_tasks()
        self._refresh_listbox()

    def _build_ui(self) -> None:
        """Construct widgets."""
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        self.task_var = tk.StringVar()
        self.task_entry = ttk.Entry(input_frame, textvariable=self.task_var)
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.task_entry.bind("<Return>", self.add_task)

        add_button = ttk.Button(input_frame, text="Add", command=self.add_task)
        add_button.pack(side=tk.LEFT, padx=(8, 0))

        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.listbox = tk.Listbox(
            list_frame,
            selectmode=tk.SINGLE,
            activestyle="none",
            height=15,
            relief=tk.FLAT,
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.config(yscrollcommand=scrollbar.set)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        toggle_button = ttk.Button(button_frame, text="Toggle Complete", command=self.toggle_selected)
        toggle_button.pack(side=tk.LEFT)

        delete_button = ttk.Button(button_frame, text="Delete", command=self.delete_selected)
        delete_button.pack(side=tk.LEFT, padx=(8, 0))

        clear_button = ttk.Button(button_frame, text="Clear Completed", command=self.clear_completed)
        clear_button.pack(side=tk.LEFT, padx=(8, 0))

        self.listbox.bind("<Double-Button-1>", self.toggle_selected)
        self.listbox.bind("<Delete>", self.delete_selected)

        base_font = tkfont.Font(font=self.listbox.cget("font"))
        self.normal_font = tkfont.Font(**base_font.actual())
        self.completed_font = tkfont.Font(**base_font.actual())
        self.completed_font.configure(overstrike=1)

    # Task management -------------------------------------------------
    def _load_tasks(self) -> None:
        """Load tasks from disk if they exist."""
        if not TASKS_FILE.exists():
            self.tasks = []
            return
        try:
            with TASKS_FILE.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, list):
                self.tasks = [task for task in data if isinstance(task, dict)]
            else:
                self.tasks = []
        except (OSError, json.JSONDecodeError) as exc:
            messagebox.showerror("Error", f"Failed to load tasks: {exc}")
            self.tasks = []

    def _save_tasks(self) -> None:
        """Persist tasks to disk."""
        try:
            with TASKS_FILE.open("w", encoding="utf-8") as fh:
                json.dump(self.tasks, fh, indent=2)
        except OSError as exc:
            messagebox.showerror("Error", f"Failed to save tasks: {exc}")

    def _refresh_listbox(self) -> None:
        """Update listbox with current tasks."""
        selected = self.listbox.curselection()
        selected_index = selected[0] if selected else None

        self.listbox.delete(0, tk.END)
        for index, task in enumerate(self.tasks):
            label = str(task.get("text", ""))
            self.listbox.insert(tk.END, label)
            done = bool(task.get("done"))
            font_to_use = self.completed_font if done else self.normal_font
            fg_color = "#888888" if done else "#000000"
            self.listbox.itemconfig(index, font=font_to_use, fg=fg_color)

        if selected_index is not None and selected_index < len(self.tasks):
            self.listbox.selection_set(selected_index)

    def add_task(self, event: tk.Event | None = None) -> None:
        """Add a new task to the list."""
        text = self.task_var.get().strip()
        if not text:
            return
        self.tasks.append({"text": text, "done": False})
        self.task_var.set("")
        self._refresh_listbox()
        self._save_tasks()
        self.task_entry.focus_set()

    def _get_selected_index(self) -> int | None:
        selection = self.listbox.curselection()
        if not selection:
            return None
        return selection[0]

    def toggle_selected(self, event: tk.Event | None = None) -> None:
        index = self._get_selected_index()
        if index is None:
            return
        task = self.tasks[index]
        task["done"] = not bool(task.get("done"))
        self.tasks[index] = task
        self._refresh_listbox()
        self._save_tasks()

    def delete_selected(self, event: tk.Event | None = None) -> None:
        index = self._get_selected_index()
        if index is None:
            return
        del self.tasks[index]
        self._refresh_listbox()
        self._save_tasks()

    def clear_completed(self) -> None:
        self.tasks = [task for task in self.tasks if not bool(task.get("done"))]
        self._refresh_listbox()
        self._save_tasks()


def main() -> None:
    root = tk.Tk()
    app = TodoApp(root)
    app.task_entry.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
