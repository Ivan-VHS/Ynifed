"""Local-first Ynifed decision archive desktop workbench."""
from __future__ import annotations

import getpass
import os
from datetime import datetime
from pathlib import Path
import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

_SOURCE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SOURCE_ROOT / "src"))

from ynifed.storage import Storage  # noqa: E402


def default_database_path() -> Path:
    if os.name == "nt":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return root / "Ivan-VHS" / "Ynifed" / "ynifed.db"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Ivan-VHS" / "Ynifed" / "ynifed.db"
    root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / "ivan-vhs" / "ynifed" / "ynifed.db"


def snapshot_matches_query(snapshot: object, query: str) -> bool:
    """Match a decision snapshot against its searchable local fields."""
    term = query.strip().casefold()
    if not term:
        return True
    values = (
        getattr(snapshot, "snapshot_id", ""),
        getattr(snapshot, "project_context", ""),
        getattr(snapshot, "author", ""),
        getattr(snapshot, "content", ""),
        " ".join(sorted(getattr(snapshot, "emotional_markers", ()) or ())),
    )
    return term in " ".join(str(value) for value in values).casefold()


class YnifedWorkbench(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Ynifed · Decision Archive")
        self.geometry("1160x780")
        self.minsize(860, 600)
        self._apply_ivhs_theme()
        self.db_path = default_database_path()
        self.selected_id: str | None = None
        self.selected_version: int | None = None
        self._build()
        self.refresh()

    def _apply_ivhs_theme(self) -> None:
        palette = {
            "page": "#050505", "surface": "#141414", "raised": "#1F1F1F",
            "active": "#2E2E2E", "ink": "#0A0A0A", "text": "#FFFFFF",
            "secondary": "#F5EED6", "muted": "#D4D4D4", "border": "#4A4A4A",
            "accent": "#FFE600", "hover": "#E09F00", "warning": "#FFC400",
            "selection": "#2E2E2E",
        }
        self.configure(background=palette["page"])
        self.option_add("*Font", ("Segoe UI", 10))
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=palette["surface"], foreground=palette["text"])
        style.configure("TFrame", background=palette["surface"])
        style.configure("TLabel", background=palette["surface"], foreground=palette["text"])
        style.configure("TLabelFrame", background=palette["surface"], foreground=palette["accent"], bordercolor=palette["border"])
        style.configure("TLabelFrame.Label", background=palette["surface"], foreground=palette["accent"])
        style.configure("TButton", background=palette["raised"], foreground=palette["text"], bordercolor=palette["border"], padding=(12, 8))
        style.map("TButton", background=[("disabled", palette["active"]), ("pressed", palette["hover"]), ("active", palette["active"])], foreground=[("disabled", palette["muted"]), ("active", palette["accent"])])
        style.configure("Accent.TButton", background=palette["accent"], foreground=palette["ink"], bordercolor=palette["accent"], font=("Segoe UI Semibold", 10))
        style.map("Accent.TButton", background=[("pressed", palette["hover"]), ("active", palette["hover"])], foreground=[("disabled", palette["muted"])])
        style.configure("TEntry", fieldbackground=palette["raised"], foreground=palette["text"], insertcolor=palette["accent"], bordercolor=palette["border"])
        style.configure("TCombobox", fieldbackground=palette["raised"], background=palette["raised"], foreground=palette["text"], arrowcolor=palette["accent"])
        style.map("TCombobox", fieldbackground=[("readonly", palette["raised"])], foreground=[("readonly", palette["text"])])
        style.configure("Treeview", background=palette["surface"], fieldbackground=palette["surface"], foreground=palette["text"], bordercolor=palette["border"], rowheight=28)
        style.configure("Treeview.Heading", background=palette["raised"], foreground=palette["secondary"], relief="flat")
        style.map("Treeview", background=[("selected", palette["selection"])], foreground=[("selected", palette["accent"])])
        style.configure("TNotebook", background=palette["page"], bordercolor=palette["border"])
        style.configure("TNotebook.Tab", background=palette["raised"], foreground=palette["secondary"], padding=(12, 7))
        style.map("TNotebook.Tab", background=[("selected", palette["active"])], foreground=[("selected", palette["accent"])])

    def _storage(self) -> Storage:
        return Storage(self.db_path)

    def _build(self) -> None:
        menu_bar = tk.Menu(self)

        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Новая запись решения…", command=self.capture)
        file_menu.add_command(label="Обновить архив", command=self.refresh)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.destroy)
        menu_bar.add_cascade(label="Файл", menu=file_menu)

        edit_menu = tk.Menu(menu_bar, tearoff=False)
        edit_menu.add_command(label="Сохранить новую редакцию", command=self.evolve)
        edit_menu.add_command(label="Копировать содержимое", command=self._copy_details)
        edit_menu.add_command(
            label="Выделить всё",
            command=lambda: (self.details.focus_set(), self.details.tag_add("sel", "1.0", "end-1c")),
        )
        menu_bar.add_cascade(label="Изменить", menu=edit_menu)

        view_menu = tk.Menu(menu_bar, tearoff=False)
        view_menu.add_command(label="Перейти к ленте решений", command=lambda: self.tree.focus_set())
        view_menu.add_command(label="Перейти к содержимому", command=lambda: self.details.focus_set())
        view_menu.add_command(label="История редакций…", command=self.show_revision_history)
        menu_bar.add_cascade(label="Вид и навигация", menu=view_menu)

        structure_menu = tk.Menu(menu_bar, tearoff=False)
        structure_menu.add_command(label="Добавить отклонённую альтернативу…", command=self.add_branch)
        structure_menu.add_command(label="Фильтр по проекту", command=lambda: self.project_filter_entry.focus_set())
        menu_bar.add_cascade(label="Структура и объекты", menu=structure_menu)

        help_menu = tk.Menu(menu_bar, tearoff=False)
        help_menu.add_command(
            label="О Ynifed",
            command=lambda: messagebox.showinfo(
                "Ynifed · Decision Archive",
                f"Локальный архив решений на SQLite.\nБаза данных: {self.db_path}\nСинхронизация с сетью не выполняется.",
                parent=self,
            ),
        )
        menu_bar.add_cascade(label="Справка и система", menu=help_menu)
        self.configure(menu=menu_bar)

        page = ttk.Frame(self, padding=18)
        page.pack(fill="both", expand=True)
        header = ttk.Frame(page)
        header.pack(fill="x")
        ttk.Label(header, text="YNIFED", font=("Segoe UI Semibold", 21)).pack(side="left")
        ttk.Label(header, text="LOCAL DECISION ARCHIVE", font=("Segoe UI", 9)).pack(side="left", padx=(14, 0), pady=(8, 0))
        self.db_label = tk.StringVar(value=str(self.db_path))
        ttk.Label(page, textvariable=self.db_label).pack(anchor="w", pady=(5, 12))
        bar = ttk.Frame(page)
        bar.pack(fill="x", pady=(0, 10))
        ttk.Label(bar, text="Search").pack(side="left")
        self.text_filter = tk.StringVar()
        self.text_filter_entry = ttk.Entry(bar, textvariable=self.text_filter, width=32)
        self.text_filter_entry.pack(side="left", padx=(8, 12))
        ttk.Label(bar, text="Project").pack(side="left")
        self.project_filter = tk.StringVar()
        self.project_filter_entry = ttk.Entry(bar, textvariable=self.project_filter, width=22)
        self.project_filter_entry.pack(side="left", padx=8)
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(bar, text="Clear filters", command=self.clear_filters).pack(side="left", padx=6)
        ttk.Button(bar, text="New decision", command=self.capture, style="Accent.TButton").pack(side="left", padx=6)
        self.text_filter_entry.bind("<Return>", lambda _event: self.refresh())
        self.project_filter_entry.bind("<Return>", lambda _event: self.refresh())
        body = ttk.Panedwindow(page, orient="horizontal")
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, padding=(0, 0, 10, 0))
        right = ttk.Frame(body, padding=(10, 0, 0, 0))
        body.add(left, weight=1)
        body.add(right, weight=2)
        ttk.Label(left, text="DECISION TIMELINE").pack(anchor="w", pady=(0, 6))
        self.tree = ttk.Treeview(left, columns=("project", "version"), show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Decision / date")
        self.tree.heading("project", text="Project")
        self.tree.heading("version", text="Rev.")
        self.tree.column("#0", width=260, stretch=True)
        self.tree.column("project", width=110, stretch=False)
        self.tree.column("version", width=50, stretch=False, anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.open_selected)
        self.timeline_summary = tk.StringVar(value="Loading local decisions…")
        ttk.Label(left, textvariable=self.timeline_summary, style="Muted.TLabel").pack(anchor="w", pady=(6, 0))
        ttk.Label(right, text="DECISION CONTENT").pack(anchor="w", pady=(0, 6))
        self.details = ScrolledText(right, wrap="word", font=("Cascadia Mono", 10), height=16)
        self.details.pack(fill="both", expand=True)
        self.details.configure(background="#0A0A0A", foreground="#FFFFFF", insertbackground="#FFE600", selectbackground="#CCA000", selectforeground="#0A0A0A", relief="flat", highlightthickness=1, highlightbackground="#4A4A4A", highlightcolor="#F7FF00")
        controls = ttk.Frame(right)
        controls.pack(fill="x", pady=(10, 0))
        ttk.Button(controls, text="Save new revision", command=self.evolve).pack(side="left")
        ttk.Button(controls, text="Revision history", command=self.show_revision_history).pack(side="left", padx=8)
        ttk.Button(controls, text="Add rejected alternative", command=self.add_branch).pack(side="left", padx=8)
        self.status = tk.StringVar(value="Local database · no network synchronization")
        ttk.Label(page, textvariable=self.status).pack(anchor="w", pady=(10, 0))

    def _copy_details(self) -> None:
        try:
            selected = self.details.get("sel.first", "sel.last")
        except tk.TclError:
            selected = self.details.get("1.0", "end-1c")
        if not selected:
            messagebox.showinfo("Копирование", "Нет текста для копирования.", parent=self)
            return
        self.clipboard_clear()
        self.clipboard_append(selected)
        self.status.set("Содержимое решения скопировано в буфер обмена.")

    def refresh(self) -> None:
        project = self.project_filter.get().strip() or None
        query = self.text_filter.get().strip().casefold()
        try:
            with self._storage() as db:
                snapshots = db.load_all_snapshots(project)
        except (OSError, sqlite3.Error) as exc:
            messagebox.showerror("Cannot open Ynifed database", str(exc))
            return
        except Exception as exc:
            messagebox.showerror("Cannot load timeline", str(exc))
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        visible = 0
        for snapshot in snapshots:
            if not snapshot_matches_query(snapshot, query):
                continue

            stamp = datetime.fromtimestamp(
                snapshot.timestamp_created / 1_000_000
            ).astimezone().strftime("%Y-%m-%d %H:%M")
            item_id = snapshot.snapshot_id
            title = snapshot.content.splitlines()[0][:90]
            self.tree.insert(
                "", "end", iid=item_id,
                text=f"{title} · {stamp}",
                values=(snapshot.project_context, snapshot.version),
            )
            visible += 1

        self.timeline_summary.set(
            f"{visible} visible of {len(snapshots)} decisions"
            if snapshots else "No decisions yet · capture the first local record"
        )
        if snapshots and visible == 0:
            self.timeline_summary.set("No matches · clear the text or project filter")
        self.status.set(
            f"{visible} shown / {len(snapshots)} loaded · local SQLite archive"
        )
        if self.selected_id and self.tree.exists(self.selected_id):
            self.tree.selection_set(self.selected_id)
        else:
            self.tree.selection_remove(*self.tree.selection())

    def clear_filters(self) -> None:
        self.text_filter.set("")
        self.project_filter.set("")
        self.refresh()

    def open_selected(self, _event: object = None) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        snapshot_id = selection[0]
        try:
            with self._storage() as db:
                snapshot = db.load_snapshot(snapshot_id)
                revisions = db.revision_history(snapshot_id)
        except Exception as exc:
            messagebox.showerror("Cannot load decision", str(exc))
            return
        if snapshot is None:
            self.status.set("Selected decision no longer exists.")
            return
        self.selected_id = snapshot.snapshot_id
        self.selected_version = snapshot.version
        self.details.delete("1.0", "end")
        self.details.insert(
            "1.0",
            f"ID: {snapshot.snapshot_id}\n"
            f"Project: {snapshot.project_context}\n"
            f"Author: {snapshot.author}\n"
            f"Version: {snapshot.version}\n"
            f"Lifecycle: {snapshot.metadata.get('lifecycle_status', 'proposed')}\n"
            f"Emotions: {', '.join(sorted(snapshot.emotional_markers)) or '—'}\n"
            f"Revisions: {len(revisions)}\n\n"
            f"{snapshot.content}\n",
        )
        self.status.set(f"Selected {snapshot.snapshot_id} · optimistic revision v{snapshot.version}")

    def capture(self) -> None:
        window = tk.Toplevel(self)
        window.title("Capture a decision")
        window.transient(self)
        window.geometry("640x460")
        panel = ttk.Frame(window, padding=14)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="Project").pack(anchor="w")
        project = tk.StringVar(value=self.project_filter.get().strip() or "default")
        ttk.Entry(panel, textvariable=project).pack(fill="x", pady=(3, 9))
        ttk.Label(panel, text="Emotions (comma-separated, optional)").pack(anchor="w")
        emotions = tk.StringVar()
        ttk.Entry(panel, textvariable=emotions).pack(fill="x", pady=(3, 9))
        ttk.Label(panel, text="Decision / context").pack(anchor="w")
        content = ScrolledText(panel, wrap="word", height=12)
        content.pack(fill="both", expand=True, pady=(3, 10))

        def save() -> None:
            text = content.get("1.0", "end-1c").strip()
            if not text:
                messagebox.showwarning("Decision required", "Enter a decision or context record.", parent=window)
                return
            try:
                with self._storage() as db:
                    snapshot = db.capture_snapshot(
                        text,
                        getpass.getuser() or "local-user",
                        project.get().strip() or "default",
                        [part.strip() for part in emotions.get().split(",") if part.strip()],
                    )
            except Exception as exc:
                messagebox.showerror("Cannot capture decision", str(exc), parent=window)
                return
            self.selected_id = snapshot.snapshot_id
            self.project_filter.set("")
            window.destroy()
            self.refresh()
            if self.tree.exists(snapshot.snapshot_id):
                self.tree.selection_set(snapshot.snapshot_id)
                self.open_selected()
            self.status.set(f"Captured decision {snapshot.snapshot_id}")

        ttk.Button(panel, text="Capture locally", command=save).pack(anchor="e")

    def evolve(self) -> None:
        if not self.selected_id or self.selected_version is None:
            messagebox.showinfo("Select a decision", "Select a decision in the timeline first.")
            return
        content = self.details.get("1.0", "end-1c")
        marker = "\n\n"
        if marker in content:
            content = content.split(marker, 1)[1]
        if not content.strip():
            messagebox.showwarning("Content required", "A decision revision cannot be empty.")
            return
        try:
            with self._storage() as db:
                updated = db.evolve(self.selected_id, content.strip(), expected_version=self.selected_version)
        except Exception as exc:
            messagebox.showerror("Revision was not saved", str(exc))
            return
        self.selected_version = updated.version
        self.refresh()
        if self.tree.exists(updated.snapshot_id):
            self.tree.selection_set(updated.snapshot_id)
            self.open_selected()
        self.status.set(f"Saved revision v{updated.version}")

    def show_revision_history(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Select a decision", "Select a decision to inspect its revisions.")
            return
        try:
            with self._storage() as db:
                revisions = db.revision_history(self.selected_id)
        except Exception as exc:
            messagebox.showerror("Cannot load revision history", str(exc))
            return
        if not revisions:
            messagebox.showinfo("Revision history", "No revisions were found for this decision.")
            return

        window = tk.Toplevel(self)
        window.title("Ynifed · Revision history")
        window.geometry("860x620")
        window.transient(self)
        panel = ttk.Frame(window, padding=12)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text=f"Decision {self.selected_id}").pack(anchor="w", pady=(0, 8))
        split = ttk.Panedwindow(panel, orient="horizontal")
        split.pack(fill="both", expand=True)
        table = ttk.Treeview(split, columns=("modified",), show="tree headings", selectmode="browse")
        table.heading("#0", text="Version")
        table.heading("modified", text="Modified")
        table.column("#0", width=90, stretch=False)
        table.column("modified", width=160, stretch=False)
        preview = ScrolledText(split, wrap="word", font=("Cascadia Mono", 10))
        split.add(table, weight=1)
        split.add(preview, weight=2)
        by_version: dict[str, dict[str, int | str]] = {}
        for revision in revisions:
            version = str(revision["version"])
            modified = datetime.fromtimestamp(int(revision["timestamp_modified"]) / 1_000_000).astimezone().strftime("%Y-%m-%d %H:%M:%S")
            table.insert("", "end", iid=version, text=f"v{version}", values=(modified,))
            by_version[version] = revision

        def display_revision(_event: object = None) -> None:
            selection = table.selection()
            if not selection:
                return
            revision = by_version[selection[0]]
            preview.delete("1.0", "end")
            preview.insert("1.0", str(revision["content"]))

        table.bind("<<TreeviewSelect>>", display_revision)
        first = str(revisions[-1]["version"])
        table.selection_set(first)
        display_revision()

    def add_branch(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Select a decision", "Select a decision first.")
            return
        alternative = simpledialog.askstring("Rejected alternative", "Describe the alternative:", parent=self)
        if not alternative:
            return
        reason = simpledialog.askstring("Rejection reason", "Why was it rejected?", parent=self)
        if not reason:
            return
        try:
            with self._storage() as db:
                db.add_branch(self.selected_id, alternative, reason)
        except Exception as exc:
            messagebox.showerror("Cannot add alternative", str(exc))
            return
        self.status.set("Rejected alternative recorded.")
        self.open_selected()


if __name__ == "__main__":
    YnifedWorkbench().mainloop()
