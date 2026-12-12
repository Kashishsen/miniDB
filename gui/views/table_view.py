"""
MiniDB - GUI Views
Module: table_view.py
Description: Table management, schema viewer, record CRUD, and custom sorting interface.
"""

import customtkinter as ctk
from typing import Any, Callable, Dict, List, Optional
from app.controller import AppController
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_DANGER,
    COLOR_ACCENT,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
)
from gui.components.table_grid import TableGrid
from gui.dialogs.create_table_dialog import CreateTableDialog
from gui.dialogs.record_dialog import RecordDialog
from gui.dialogs.confirm_dialog import ConfirmDialog
from dsa.sorting import merge_sort, quick_sort


class TableView(ctk.CTkFrame):
    """Table explorer and record CRUD manager."""

    def __init__(self, master, controller: AppController, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.navigate = nav_callback
        self.selected_table_name: Optional[str] = None
        self.selected_record: Optional[Dict[str, Any]] = None

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=2)  # Left table selector
        self.grid_columnconfigure(1, weight=8)  # Right records area

        # -------------------------------------------------------------
        # Left Panel: Table Explorer
        # -------------------------------------------------------------
        left_panel = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(20, 8), pady=16)
        left_panel.grid_rowconfigure(2, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            left_panel,
            text="📊 Tables Explorer",
            font=(FONT_FAMILY, 14, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(14, 8))

        ctk.CTkButton(
            left_panel,
            text="+ Create Table",
            font=(FONT_FAMILY, 11, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            height=32,
            command=self._on_create_table_dialog,
        ).grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))

        # Tables scroll list
        self.tables_scroll = ctk.CTkScrollableFrame(left_panel, fg_color="#141B2D", corner_radius=8)
        self.tables_scroll.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))

        # -------------------------------------------------------------
        # Right Panel: Table Schema & Records Grid
        # -------------------------------------------------------------
        self.right_panel = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 20), pady=16)
        self.right_panel.grid_rowconfigure(2, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        # Right Top Header
        self.header_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))

        self.table_title = ctk.CTkLabel(
            self.header_frame,
            text="Select a table",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        )
        self.table_title.pack(side="left")

        self.drop_table_btn = ctk.CTkButton(
            self.header_frame,
            text="Drop Table",
            font=(FONT_FAMILY, 10),
            fg_color="#334155",
            hover_color=COLOR_DANGER,
            width=90,
            height=28,
            command=self._on_drop_table,
        )
        self.drop_table_btn.pack(side="right")

        # Schema & Sorting Controls Bar
        controls_frame = ctk.CTkFrame(self.right_panel, fg_color="#141B2D", corner_radius=8)
        controls_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))

        # CRUD buttons row
        crud_box = ctk.CTkFrame(controls_frame, fg_color="transparent")
        crud_box.pack(fill="x", padx=10, pady=8)

        ctk.CTkButton(
            crud_box,
            text="+ Insert Record",
            font=(FONT_FAMILY, 11, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            height=30,
            command=self._on_insert_record,
        ).pack(side="left", padx=(0, 6))

        self.edit_btn = ctk.CTkButton(
            crud_box,
            text="✏ Edit",
            font=(FONT_FAMILY, 11),
            fg_color="#334155",
            hover_color="#475569",
            height=30,
            width=80,
            command=self._on_edit_record,
        )
        self.edit_btn.pack(side="left", padx=4)

        self.del_btn = ctk.CTkButton(
            crud_box,
            text="🗑 Delete",
            font=(FONT_FAMILY, 11),
            fg_color="#334155",
            hover_color=COLOR_DANGER,
            height=30,
            width=80,
            command=self._on_delete_record,
        )
        self.del_btn.pack(side="left", padx=4)

        # Sorting controls
        sort_box = ctk.CTkFrame(crud_box, fg_color="transparent")
        sort_box.pack(side="right")

        ctk.CTkLabel(sort_box, text="Sort by:", font=(FONT_FAMILY, 10)).pack(side="left", padx=(0, 4))
        self.sort_col_menu = ctk.CTkOptionMenu(sort_box, values=["None"], width=100, height=28, fg_color="#1E293B")
        self.sort_col_menu.pack(side="left", padx=4)

        self.sort_algo_menu = ctk.CTkOptionMenu(
            sort_box,
            values=["Merge Sort (Stable)", "Quick Sort"],
            width=140,
            height=28,
            fg_color="#1E293B",
        )
        self.sort_algo_menu.pack(side="left", padx=4)

        self.sort_order_menu = ctk.CTkOptionMenu(sort_box, values=["Ascending", "Descending"], width=100, height=28, fg_color="#1E293B")
        self.sort_order_menu.pack(side="left", padx=4)

        ctk.CTkButton(
            sort_box,
            text="Sort",
            font=(FONT_FAMILY, 10, "bold"),
            fg_color=COLOR_ACCENT,
            hover_color="#7C3AED",
            width=60,
            height=28,
            command=self._on_custom_sort,
        ).pack(side="left", padx=(4, 0))

        # Main Table Grid Widget
        self.grid_widget = TableGrid(self.right_panel, on_select=self._on_row_selected)
        self.grid_widget.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 8))

        # Footer Status bar
        self.status_bar = ctk.CTkLabel(
            self.right_panel,
            text="No table selected",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.status_bar.grid(row=3, column=0, sticky="w", padx=20, pady=(0, 10))

    def refresh(self):
        """Refreshes table list and current table records."""
        for w in self.tables_scroll.winfo_children():
            w.destroy()

        active_db = self.controller.active_db
        if not active_db:
            self.table_title.configure(text="No Database Opened")
            self.status_bar.configure(text="Please open or create a database first from Databases tab.")
            self.grid_widget.clear()
            ctk.CTkLabel(
                self.tables_scroll,
                text="No DB Open",
                font=(FONT_FAMILY, 10),
                text_color=COLOR_TEXT_MUTED,
            ).pack(pady=10)
            return

        tables = active_db.list_tables()
        if not tables:
            self.table_title.configure(text=f"Database: {active_db.name} (0 Tables)")
            self.status_bar.configure(text="No tables created yet. Click '+ Create Table' to start.")
            self.grid_widget.clear()
            ctk.CTkLabel(
                self.tables_scroll,
                text="No tables created.",
                font=(FONT_FAMILY, 10),
                text_color=COLOR_TEXT_MUTED,
            ).pack(pady=10)
            return

        # Ensure selected table is valid
        if not self.selected_table_name or self.selected_table_name not in tables:
            self.selected_table_name = tables[0]

        # Populate tables sidebar
        for tname in tables:
            is_active = (tname == self.selected_table_name)
            btn = ctk.CTkButton(
                self.tables_scroll,
                text=f"  {tname}",
                font=(FONT_FAMILY, 11, "bold" if is_active else "normal"),
                fg_color=COLOR_PRIMARY if is_active else "#1E293B",
                hover_color=COLOR_PRIMARY_HOVER if is_active else "#2D3B4F",
                anchor="w",
                height=32,
                command=lambda name=tname: self._select_table(name),
            )
            btn.pack(fill="x", pady=2)

        # Load selected table data
        self._load_table_data(self.selected_table_name)

    def _select_table(self, table_name: str):
        self.selected_table_name = table_name
        self.refresh()

    def _load_table_data(self, table_name: str, records: Optional[List[Any]] = None):
        table = self.controller.get_table(table_name)
        if not table:
            return

        cols = table.schema.column_names()
        # Update sort columns menu
        self.sort_col_menu.configure(values=cols)
        if cols:
            self.sort_col_menu.set(cols[0])

        self.table_title.configure(text=f"Table: {table.name}  ({len(table)} records)")

        # Prepare rows
        target_records = records if records is not None else table.to_list()
        rows = [[r.get(c) for c in cols] for r in target_records]

        self.grid_widget.set_data(cols, rows)
        pk_info = f"PK: {table.schema.primary_key}" if table.schema.primary_key else "No PK"
        self.status_bar.configure(
            text=f"Table '{table.name}' | {len(cols)} columns ({pk_info}) | {len(rows)} record(s) loaded."
        )

    def _on_row_selected(self, row_dict: Dict[str, Any]):
        self.selected_record = row_dict

    def _on_custom_sort(self):
        """Applies Merge Sort or Quick Sort on the active table's records."""
        if not self.selected_table_name:
            return

        table = self.controller.get_table(self.selected_table_name)
        if not table:
            return

        col = self.sort_col_menu.get()
        algo_choice = self.sort_algo_menu.get()
        order_choice = self.sort_order_menu.get()
        is_asc = (order_choice == "Ascending")

        records = table.to_list()
        if not records:
            return

        if "Quick" in algo_choice:
            res = quick_sort(records, key_extractor=col, ascending=is_asc)
        else:
            res = merge_sort(records, key_extractor=col, ascending=is_asc)

        self._load_table_data(self.selected_table_name, records=res.sorted_items)
        self.status_bar.configure(
            text=f"Sorted by '{col}' ({order_choice}) using {res.algorithm_name} in {res.execution_time_ms:.3f}ms ({res.comparisons} comparisons)"
        )

    def _on_insert_record(self):
        if not self.selected_table_name:
            return
        table = self.controller.get_table(self.selected_table_name)
        if not table:
            return

        RecordDialog(
            self.winfo_toplevel(),
            table=table,
            on_save=lambda data: self._handle_insert(table.name, data),
        )

    def _handle_insert(self, tname: str, data: Dict[str, Any]):
        self.controller.insert_record(tname, data)
        self.refresh()

    def _on_edit_record(self):
        if not self.selected_table_name or not self.selected_record:
            return
        table = self.controller.get_table(self.selected_table_name)
        if not table:
            return

        RecordDialog(
            self.winfo_toplevel(),
            table=table,
            existing_record=self.selected_record,
            on_save=lambda data: self._handle_update(table, data),
        )

    def _handle_update(self, table, data: Dict[str, Any]):
        pk_col = table.schema.primary_key
        if not pk_col:
            return
        pk_val = self.selected_record.get(pk_col)
        self.controller.update_record_by_pk(table.name, pk_col, pk_val, data)
        self.refresh()

    def _on_delete_record(self):
        if not self.selected_table_name or not self.selected_record:
            return
        table = self.controller.get_table(self.selected_table_name)
        if not table:
            return

        pk_col = table.schema.primary_key
        if not pk_col:
            return
        pk_val = self.selected_record.get(pk_col)

        ConfirmDialog(
            self.winfo_toplevel(),
            title="Delete Record",
            message=f"Are you sure you want to delete record where {pk_col} = {pk_val}?",
            confirm_text="Delete Record",
            on_confirm=lambda: self._handle_delete_record(table.name, pk_col, pk_val),
        )

    def _handle_delete_record(self, tname: str, pk_col: str, pk_val: Any):
        self.controller.delete_record_by_pk(tname, pk_col, pk_val)
        self.selected_record = None
        self.refresh()

    def _on_create_table_dialog(self):
        if not self.controller.active_db:
            return
        CreateTableDialog(self.winfo_toplevel(), on_create=self._handle_create_table)

    def _handle_create_table(self, tname: str, schema):
        self.controller.create_table(tname, schema)
        self.selected_table_name = tname
        self.refresh()

    def _on_drop_table(self):
        if not self.selected_table_name:
            return
        tname = self.selected_table_name
        ConfirmDialog(
            self.winfo_toplevel(),
            title="Drop Table",
            message=f"Are you sure you want to permanently drop table '{tname}' and delete all its records?",
            confirm_text="Drop Table",
            on_confirm=lambda: self._handle_drop_table(tname),
        )

    def _handle_drop_table(self, tname: str):
        self.controller.drop_table(tname)
        self.selected_table_name = None
        self.refresh()
