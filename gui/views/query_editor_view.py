"""
MiniDB - GUI Views
Module: query_editor_view.py
Description: SQL Query Editor with syntax templates, multi-line editor,
tabular execution result viewer, and Query History panel powered by custom Stack.
"""

import customtkinter as ctk
from typing import Callable, Optional
from app.controller import AppController
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_DANGER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
    FONT_CODE,
)
from gui.components.table_grid import TableGrid


class QueryEditorView(ctk.CTkFrame):
    """Interactive SQL query execution environment."""

    SAMPLE_QUERIES = [
        "-- Select all records from Students",
        "SELECT * FROM Students",
        "-- Filter students with GPA > 3.5 ordered by age",
        "SELECT student_id, name, gpa, age FROM Students WHERE gpa > 3.5 ORDER BY age DESC",
        "-- Insert a new student",
        "INSERT INTO Students VALUES (109, 'Priya Nair', 21, 3.82, 'Data Science', True)",
        "-- Update student record",
        "UPDATE Students SET gpa = 3.95 WHERE student_id = 101",
        "-- Create a BST index on GPA for range searches",
        "CREATE INDEX ON Students (gpa) USING BST",
        "-- Delete a student record",
        "DELETE FROM Students WHERE student_id = 109",
    ]

    def __init__(self, master, controller: AppController, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.navigate = nav_callback
        # Navigation cursor for the existing Stack-backed query history.
        # -1 means the user is not currently browsing an older query.
        self._history_queries = []
        self._history_index = -1

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=8)  # Query Editor & Results
        self.grid_columnconfigure(1, weight=2)  # Query History (Stack)

        # -------------------------------------------------------------
        # Left Main Section: Editor + Results
        # -------------------------------------------------------------
        main_box = ctk.CTkFrame(self, fg_color="transparent")
        main_box.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(20, 8), pady=16)
        main_box.grid_rowconfigure(2, weight=1)
        main_box.grid_columnconfigure(0, weight=1)

        # 1. Editor Toolbar
        toolbar = ctk.CTkFrame(main_box, fg_color=COLOR_CARD_DARK, corner_radius=10, height=52)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        toolbar.grid_propagate(False)

        ctk.CTkButton(
            toolbar,
            text="▶ Run Query",
            font=(FONT_FAMILY, 11, "bold"),
            fg_color=COLOR_SUCCESS,
            hover_color="#059669",
            width=110,
            height=32,
            command=self._on_run_query,
        ).pack(side="left", padx=(14, 8), pady=10)

        ctk.CTkButton(
            toolbar,
            text="Clear",
            font=(FONT_FAMILY, 10),
            fg_color="#334155",
            hover_color="#475569",
            width=70,
            height=32,
            command=self._on_clear_editor,
        ).pack(side="left", padx=4)

        self.previous_query_btn = ctk.CTkButton(
            toolbar,
            text="← Previous Query",
            font=(FONT_FAMILY, 10),
            fg_color="#334155",
            hover_color="#475569",
            width=112,
            height=32,
            command=self._show_previous_query,
            state="disabled",
        )
        self.previous_query_btn.pack(side="left", padx=(10, 4))

        self.next_query_btn = ctk.CTkButton(
            toolbar,
            text="Next Query →",
            font=(FONT_FAMILY, 10),
            fg_color="#334155",
            hover_color="#475569",
            width=100,
            height=32,
            command=self._show_next_query,
            state="disabled",
        )
        self.next_query_btn.pack(side="left", padx=4)

        # Template dropdown
        self.template_menu = ctk.CTkOptionMenu(
            toolbar,
            values=[
                "Insert SQL Template...",
                "SELECT * FROM table",
                "SELECT cols FROM table WHERE cond",
                "INSERT INTO table VALUES (...)",
                "UPDATE table SET col = val WHERE cond",
                "DELETE FROM table WHERE cond",
                "CREATE TABLE table (col TYPE, ...)",
                "CREATE INDEX ON table (col) USING HASH",
            ],
            width=220,
            height=32,
            fg_color="#1E293B",
            command=self._on_template_selected,
        )
        self.template_menu.pack(side="right", padx=14)

        # 2. SQL Text Input Box
        self.editor_text = ctk.CTkTextbox(
            main_box,
            font=(FONT_CODE, 12),
            fg_color="#111827",
            text_color="#F8FAFC",
            border_width=1,
            border_color="#334155",
            corner_radius=8,
            height=130,
        )
        self.editor_text.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.editor_text.insert("1.0", "SELECT * FROM Students;\n")

        # Keybinding for Ctrl+Enter
        self.editor_text.bind("<Control-Return>", lambda event: self._on_run_query())

        # 3. Lower Results Panel
        results_panel = ctk.CTkFrame(main_box, fg_color=COLOR_CARD_DARK, corner_radius=10)
        results_panel.grid(row=2, column=0, sticky="nsew")
        results_panel.grid_rowconfigure(1, weight=1)
        results_panel.grid_columnconfigure(0, weight=1)

        # Results header status
        self.results_header = ctk.CTkFrame(results_panel, fg_color="transparent")
        self.results_header.grid(row=0, column=0, sticky="ew", padx=16, pady=8)

        self.status_pill = ctk.CTkLabel(
            self.results_header,
            text=" READY ",
            font=(FONT_FAMILY, 9, "bold"),
            text_color="#FFFFFF",
            fg_color="#475569",
            corner_radius=4,
        )
        self.status_pill.pack(side="left", padx=(0, 8))

        self.status_msg = ctk.CTkLabel(
            self.results_header,
            text="Execute a query to view results.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.status_msg.pack(side="left")

        self.time_lbl = ctk.CTkLabel(
            self.results_header,
            text="",
            font=(FONT_FAMILY, 10, "bold"),
            text_color="#93C5FD",
        )
        self.time_lbl.pack(side="right")

        # Results Grid
        self.results_grid = TableGrid(results_panel)
        self.results_grid.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 12))

        # -------------------------------------------------------------
        # Right Section: Query History (Stack)
        # -------------------------------------------------------------
        right_panel = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10)
        right_panel.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(8, 20), pady=16)
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            right_panel,
            text="🕒 Query History\n(Stack LIFO)",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            justify="left",
        ).grid(row=0, column=0, sticky="w", padx=14, pady=12)

        self.history_scroll = ctk.CTkScrollableFrame(right_panel, fg_color="#141B2D", corner_radius=8)
        self.history_scroll.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))

    def refresh(self):
        """Refreshes query history from the Stack and resets navigation."""
        self._history_queries = self.controller.get_recent_queries()
        self._history_index = -1
        self._update_history_navigation_buttons()

        for w in self.history_scroll.winfo_children():
            w.destroy()

        queries = self._history_queries
        if not queries:
            ctk.CTkLabel(
                self.history_scroll,
                text="No executed queries.",
                font=(FONT_FAMILY, 10),
                text_color=COLOR_TEXT_MUTED,
            ).pack(pady=10)
            return

        for q in queries:
            btn = ctk.CTkButton(
                self.history_scroll,
                text=q if len(q) < 32 else q[:29] + "...",
                font=(FONT_CODE, 9),
                fg_color="#1E293B",
                hover_color="#2D3B4F",
                anchor="w",
                height=26,
                command=lambda sql=q: self.set_sql_text(sql),
            )
            btn.pack(fill="x", pady=2)

    def set_sql_text(self, sql: str):
        """Sets the editor content to the given SQL query."""
        self.editor_text.delete("1.0", "end")
        self.editor_text.insert("1.0", sql.strip())

    def _update_history_navigation_buttons(self):
        """Enable navigation buttons only when a query exists in that direction."""
        has_queries = bool(self._history_queries)
        self.previous_query_btn.configure(
            state="normal" if has_queries and self._history_index < len(self._history_queries) - 1 else "disabled"
        )
        self.next_query_btn.configure(
            state="normal" if self._history_index > 0 else "disabled"
        )

    def _show_previous_query(self):
        """Move toward older queries (newest-to-oldest Stack order)."""
        if not self._history_queries:
            return
        if self._history_index < len(self._history_queries) - 1:
            self._history_index += 1
            self.set_sql_text(self._history_queries[self._history_index])
        self._update_history_navigation_buttons()

    def _show_next_query(self):
        """Move toward newer queries without removing anything from the Stack."""
        if self._history_index > 0:
            self._history_index -= 1
            self.set_sql_text(self._history_queries[self._history_index])
        self._update_history_navigation_buttons()

    def _on_run_query(self):
        sql = self.editor_text.get("1.0", "end").strip()
        if not sql:
            return

        result = self.controller.execute_query(sql)

        if result.success:
            self.status_pill.configure(text=" SUCCESS ", fg_color=COLOR_SUCCESS)
            self.status_msg.configure(text=result.message, text_color=COLOR_TEXT_PRIMARY)
            self.time_lbl.configure(text=f"⏱ {result.execution_time_ms:.3f} ms")
            self.results_grid.set_data(result.columns, result.rows)
        else:
            self.status_pill.configure(text=" ERROR ", fg_color=COLOR_DANGER)
            self.status_msg.configure(text=result.message, text_color="#FCA5A5")
            self.time_lbl.configure(text=f"⏱ {result.execution_time_ms:.3f} ms")
            self.results_grid.clear()

        self.refresh()

    def _on_clear_editor(self):
        self.editor_text.delete("1.0", "end")

    def _on_template_selected(self, choice: str):
        templates = {
            "SELECT * FROM table": "SELECT * FROM Students;",
            "SELECT cols FROM table WHERE cond": "SELECT name, gpa FROM Students WHERE gpa >= 3.5 ORDER BY gpa DESC;",
            "INSERT INTO table VALUES (...)": "INSERT INTO Students VALUES (110, 'Aman Gupta', 22, 3.70, 'CS', True);",
            "UPDATE table SET col = val WHERE cond": "UPDATE Students SET gpa = 3.90 WHERE student_id = 101;",
            "DELETE FROM table WHERE cond": "DELETE FROM Students WHERE student_id = 110;",
            "CREATE TABLE table (col TYPE, ...)": "CREATE TABLE Employees (emp_id INT PRIMARY KEY, name STRING, salary FLOAT);",
            "CREATE INDEX ON table (col) USING HASH": "CREATE INDEX ON Students (name) USING HASH;",
        }
        if choice in templates:
            self.set_sql_text(templates[choice])
        self.template_menu.set("Insert SQL Template...")
