"""
MiniDB - GUI Components
Module: table_grid.py
Description: Modern dark-themed table display widget for records and query results.
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from typing import Any, Callable, Dict, List, Optional
from app.constants import (
    COLOR_BG_DARK,
    COLOR_CARD_DARK,
    COLOR_BORDER,
    COLOR_PRIMARY,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    FONT_FAMILY,
)


class TableGrid(ctk.CTkFrame):
    """
    High-performance, dark-themed tabular data grid with sorting,
    selection tracking, and scrollbars.
    """

    def __init__(self, master, on_select: Optional[Callable[[Dict[str, Any]], None]] = None, **kwargs):
        super().__init__(master, fg_color=COLOR_CARD_DARK, corner_radius=8, **kwargs)
        self.on_select_callback: Optional[Callable[[Dict[str, Any]], None]] = on_select
        self.columns: List[str] = []
        self.rows_data: List[List[Any]] = []

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        """Configures ttk style for seamless dark aesthetic."""
        style = ttk.Style()
        style.theme_use("clam")

        # Treeview styling
        style.configure(
            "MiniDB.Treeview",
            background="#202327",
            foreground=COLOR_TEXT_PRIMARY,
            fieldbackground="#202327",
            rowheight=30,
            font=(FONT_FAMILY, 10),
            borderwidth=0,
            relief="flat",
        )
        style.map(
            "MiniDB.Treeview",
            background=[("selected", COLOR_PRIMARY)],
            foreground=[("selected", "#FFFFFF")],
        )

        # Header styling
        style.configure(
            "MiniDB.Treeview.Heading",
            background="#17191C",
            foreground="#A6E22E",
            relief="flat",
            font=(FONT_FAMILY, 10, "bold"),
            padding=(8, 6),
        )
        style.map(
            "MiniDB.Treeview.Heading",
            background=[("active", "#262A2F")],
            foreground=[("active", "#FFFFFF")],
        )

    def _build_ui(self):
        """Constructs Treeview and scrollbars within frame."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self,
            style="MiniDB.Treeview",
            selectmode="browse",
            show="headings",
        )
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(2, 0), pady=(2, 0))

        # Scrollbars
        self.vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.vsb.grid(row=0, column=1, sticky="ns", pady=2)

        self.hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.hsb.grid(row=1, column=0, sticky="ew", padx=2)

        self.tree.configure(xscrollcommand=self.hsb.set, yscrollcommand=self.vsb.set)

        # Alternating row colors
        self.tree.tag_configure("oddrow", background="#202327")
        self.tree.tag_configure("evenrow", background="#262A2F")

        # Events
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def set_data(self, columns: List[str], rows: List[List[Any]]) -> None:
        """Loads column headers and rows into the grid."""
        self.columns = columns
        self.rows_data = rows
        self.clear()

        if not columns:
            return

        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col, anchor="w")
            # Set dynamic column width based on column title length
            col_width = max(110, len(col) * 14)
            self.tree.column(col, width=col_width, minwidth=70, anchor="w")

        for idx, row in enumerate(rows):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            formatted_vals = [str(v) if v is not None else "NULL" for v in row]
            self.tree.insert("", "end", iid=str(idx), values=formatted_vals, tags=(tag,))

    def clear(self) -> None:
        """Clears all rows and columns."""
        for item in self.tree.get_children():
            self.tree.delete(item)

    def get_selected_row(self) -> Optional[Dict[str, Any]]:
        """Returns the dictionary of the currently selected row."""
        selected = self.tree.selection()
        if not selected:
            return None

        idx = int(selected[0])
        if 0 <= idx < len(self.rows_data):
            row_vals = self.rows_data[idx]
            return dict(zip(self.columns, row_vals))
        return None

    def _on_tree_select(self, event):
        if self.on_select_callback:
            row_dict = self.get_selected_row()
            if row_dict:
                self.on_select_callback(row_dict)
