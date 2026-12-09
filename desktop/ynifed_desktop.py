"""Local-first Ynifed decision archive desktop workbench."""
from __future__ import annotations

import getpass
import os
from datetime import datetime
from pathlib import Path
import sqlite3
import sys
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

_SOURCE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SOURCE_ROOT / "src"))

from ynifed.storage import Storage  # noqa: E402
from ynifed.sql_inspector import QueryResult, ReadOnlyQueryError, execute_read_only  # noqa: E402


def default_database_path() -> Path:
    if os.name == "nt":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return root / "Ivan-VHS" / "Ynifed" / "ynifed.db"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Ivan-VHS" / "Ynifed" / "ynifed.db"
    root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / "ivan-vhs" / "ynifed" / "ynifed.db"


class YnifedWorkbench(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Ynifed · Decision Archive")
        self.geometry("1160x780")
        self.minsize(860, 600)
        self.db_path = default_database_path()
        self.selected_id: str | None = None
        self.selected_version: int | None = None
        self._build()
        self.refresh()

    def _storage(self) -> Storage:
        return Storage(self.db_path)

    def _build(self) -> None:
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
        ttk.Label(bar, text="Project filter").pack(side="left")
        self.project_filter = tk.StringVar()
        ttk.Entry(bar, textvariable=self.project_filter, width=28).pack(side="left", padx=8)
        ttk.Button(bar, text="Refresh timeline", command=self.refresh).pack(side="left")
        ttk.Button(bar, text="SQL Explorer · read only", command=self.open_sql_explorer).pack(side="left", padx=8)
        ttk.Button(bar, text="New decision", command=self.capture).pack(side="left", padx=8)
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
        ttk.Label(right, text="DECISION CONTENT").pack(anchor="w", pady=(0, 6))
        self.details = ScrolledText(right, wrap="word", font=("Cascadia Mono", 10), height=16)
        self.details.pack(fill="both", expand=True)
        controls = ttk.Frame(right)
        controls.pack(fill="x", pady=(10, 0))
        ttk.Button(controls, text="Save new revision", command=self.evolve).pack(side="left")
        ttk.Button(controls, text="Revision history", command=self.show_revision_history).pack(side="left", padx=8)
        ttk.Button(controls, text="Add rejected alternative", command=self.add_branch).pack(side="left", padx=8)
        self.status = tk.StringVar(value="Local database · no network synchronization")
        ttk.Label(page, textvariable=self.status).pack(anchor="w", pady=(10, 0))

    def open_sql_explorer(self) -> None:
        """Open a bounded SQL workbench that cannot mutate the archive."""
        window = tk.Toplevel(self)
        window.title("Ynifed · Read-only SQL Explorer")
        window.geometry("1080x700")
        window.minsize(760, 480)
        window.transient(self)

        panel = ttk.Frame(window, padding=14)
        panel.pack(fill="both", expand=True)
        ttk.Label(
            panel,
            text="READ-ONLY SQLITE WORKBENCH",
            font=("Segoe UI Semibold", 11),
        ).pack(anchor="w")
        ttk.Label(
            panel,
            text="Only SELECT and WITH queries are accepted. The database is opened read-only; writes, schema changes and extension loading are denied.",
            wraplength=980,
        ).pack(anchor="w", pady=(4, 10))

        query_box = ScrolledText(
            panel,
            wrap="none",
            height=9,
            font=("Cascadia Mono", 10),
            undo=True,
        )
        query_box.pack(fill="x", expand=False)
        query_box.insert(
            "1.0",
            "SELECT project_context, COUNT(*) AS decisions, MAX(timestamp_created) AS latest_us\n"
            "FROM snapshots\n"
            "GROUP BY project_context\n"
            "ORDER BY latest_us DESC\n"
            "LIMIT 100;",
        )

        actions = ttk.Frame(panel)
        actions.pack(fill="x", pady=(8, 10))
        status = tk.StringVar(value="Local database · read only · up to 250 rows")
        ttk.Label(actions, textvariable=status).pack(side="left")

        result_frame = ttk.Frame(panel)
        result_frame.pack(fill="both", expand=True)
        results = ttk.Treeview(result_frame, show="headings", selectmode="browse")
        vertical = ttk.Scrollbar(result_frame, orient="vertical", command=results.yview)
        horizontal = ttk.Scrollbar(result_frame, orient="horizontal", command=results.xview)
        results.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        results.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        result_frame.rowconfigure(0, weight=1)
        result_frame.columnconfigure(0, weight=1)

        def render_result(result: QueryResult) -> None:
            for item in results.get_children():
                results.delete(item)
            column_ids = tuple(f"column_{index}" for index in range(len(result.columns)))
            results["columns"] = column_ids
            for key, heading in zip(column_ids, result.columns):
                results.heading(key, text=heading)
                results.column(key, width=180, minwidth=80, stretch=True)
            for row in result.rows:
                results.insert("", "end", values=row)

            suffix = " · result truncated" if result.truncated else ""
            status.set(
                f"{len(result.rows)} rows · {len(result.columns)} columns · "
                f"{result.elapsed_ms:.1f} ms{suffix}"
            )

        run_button = ttk.Button(actions, text="Run SELECT")
        run_button.pack(side="right")

        def run_query() -> None:
            statement = query_box.get("1.0", "end-1c")
            run_button.configure(state="disabled")
            status.set("Running bounded read-only query…")

            def worker() -> None:
                try:
                    result = execute_read_only(self.db_path, statement)
                except ReadOnlyQueryError as exc:
                    message = str(exc)

                    def reject() -> None:
                        if window.winfo_exists():
                            run_button.configure(state="normal")
                            status.set(f"Query rejected · {message}")
                    try:
                        window.after(0, reject)
                    except tk.TclError:
                        pass
                    return

                def publish() -> None:
                    if not window.winfo_exists():
                        return
                    render_result(result)
                    run_button.configure(state="normal")

                try:
                    window.after(0, publish)
                except tk.TclError:
                    pass

            worker_thread = threading.Thread(
                target=worker,
                name="ynifed-readonly-sql",
                daemon=True,
            )
            try:
                worker_thread.start()
            except RuntimeError as exc:
                run_button.configure(state="normal")
                status.set(f"Could not start SQL worker · {exc}")

        run_button.configure(command=run_query)

        def clear_results() -> None:
            items = results.get_children()
            if items:
                results.delete(*items)
            status.set("Results cleared · database remains read only")

        ttk.Button(actions, text="Clear results", command=clear_results).pack(
            side="right", padx=(0, 8)
        )
        query_box.bind(
            "<Control-Return>",
            lambda _event: (run_query(), "break")[1],
        )
        query_box.focus_set()

    def refresh(self) -> None:
        project = self.project_filter.get().strip() or None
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
        for snapshot in snapshots:
            stamp = datetime.fromtimestamp(snapshot.timestamp_created / 1_000_000).astimezone().strftime("%Y-%m-%d %H:%M")
            item_id = snapshot.snapshot_id
            title = snapshot.content.splitlines()[0][:90]
            self.tree.insert(
                "", "end", iid=item_id,
                text=f"{title} · {stamp}",
                values=(snapshot.project_context, snapshot.version),
            )
        self.status.set(f"{len(snapshots)} decisions · local SQLite archive")
        if self.selected_id and self.tree.exists(self.selected_id):
            self.tree.selection_set(self.selected_id)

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
