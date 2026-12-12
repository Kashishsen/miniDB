"""
MiniDB - GUI Dialogs
Module: create_table_dialog.py
Description: Interactive modal dialog for defining table schema and columns.
"""

import customtkinter as ctk
from typing import Callable, List
from core.column import Column, DataType
from core.schema import Schema
from app.constants import (
    COLOR_BG_DARK,
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_DANGER,
    COLOR_ACCENT,
    FONT_FAMILY,
    SUPPORTED_DATA_TYPES,
)


class CreateTableDialog(ctk.CTkToplevel):
    """Dynamic schema designer modal dialog."""

    def __init__(self, parent, on_create: Callable[[str, Schema], None]):
        super().__init__(parent)
        self.title("Create Table Schema")
        self.geometry("640x600")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_DARK)
        self.on_create = on_create

        self.transient(parent)
        self.grab_set()

        self.column_rows = []
        self._build_ui()
        self.center_window(parent)

    def center_window(self, parent):
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_x()
        py = parent.winfo_y()
        w, h = 640, 600
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        card = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=12)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            card,
            text="📊 Create New Table",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w", padx=20, pady=(16, 4))

        # Table Name Row
        name_row = ctk.CTkFrame(card, fg_color="transparent")
        name_row.pack(fill="x", padx=20, pady=(4, 12))

        ctk.CTkLabel(name_row, text="Table Name *", font=(FONT_FAMILY, 11, "bold")).pack(side="left", padx=(0, 10))
        self.table_name_entry = ctk.CTkEntry(name_row, placeholder_text="e.g. Students", width=220, height=32)
        self.table_name_entry.pack(side="left")

        # Column Header Label
        ctk.CTkLabel(
            card,
            text="Column Definitions (Define at least one column)",
            font=(FONT_FAMILY, 11, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w", padx=20, pady=(4, 4))

        # Scrollable Frame for dynamic columns
        self.cols_scroll = ctk.CTkScrollableFrame(card, fg_color="#202327", height=150, corner_radius=8)
        self.cols_scroll.pack(
        fill="both",
        expand=False,
        padx=20,
        pady=(0, 8)
        )

        # Add initial primary key column
        self._add_column_row(default_name="id", default_type="INT", default_pk=True)
        self._add_column_row(default_name="name", default_type="STRING", default_pk=False)

        # Toolbar under column list: + Add Column
        tool_row = ctk.CTkFrame(card, fg_color="transparent")
        tool_row.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkButton(
            tool_row,
            text="+ Add Another Column",
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=160,
            height=28,
            font=(FONT_FAMILY, 10, "bold"),
            command=self._add_column_row,
        ).pack(side="left")

        # Error label
        self.error_label = ctk.CTkLabel(card, text="", font=(FONT_FAMILY, 10), text_color="#D95C5C")
        self.error_label.pack(anchor="w", padx=20, pady=(0, 4))

        # Bottom Buttons
        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", side="bottom", padx=20, pady=16)

        ctk.CTkButton(
            btn_row,
            text="Cancel",
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=100,
            command=self.destroy,
        ).pack(side="left")

        ctk.CTkButton(
            btn_row,
            text="Create Table",
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=140,
            command=self._do_create,
        ).pack(side="right")

    def _add_column_row(self, default_name: str = "", default_type: str = "STRING", default_pk: bool = False):
        row_frame = ctk.CTkFrame(self.cols_scroll, fg_color="#262A2F", corner_radius=6, height=36)
        row_frame.pack(fill="x", pady=3, padx=2)

        # Col Name
        name_entry = ctk.CTkEntry(row_frame, placeholder_text="Column Name", width=160, height=30)
        if default_name:
            name_entry.insert(0, default_name)
        name_entry.pack(side="left", padx=(6, 6), pady=4)

        # Type Dropdown
        type_dropdown = ctk.CTkOptionMenu(
            row_frame,
            values=SUPPORTED_DATA_TYPES,
            width=100,
            height=30,
            fg_color="#3A4047",
            button_color=COLOR_PRIMARY,
        )
        type_dropdown.set(default_type)
        type_dropdown.pack(side="left", padx=(0, 6), pady=4)

        # Primary Key Checkbox
        pk_var = ctk.BooleanVar(value=default_pk)
        pk_cb = ctk.CTkCheckBox(
            row_frame,
            text="PK",
            variable=pk_var,
            width=50,
            font=(FONT_FAMILY, 10, "bold"),
            checkbox_width=18,
            checkbox_height=18,
        )
        pk_cb.pack(side="left", padx=(4, 6), pady=4)

        # Remove row button
        del_btn = ctk.CTkButton(
            row_frame,
            text="✕",
            width=28,
            height=28,
            fg_color="#3A4047",
            hover_color=COLOR_DANGER,
            font=(FONT_FAMILY, 10, "bold"),
            command=lambda: self._remove_column_row(row_info),
        )
        del_btn.pack(side="right", padx=(0, 6), pady=4)

        row_info = {
            "frame": row_frame,
            "name": name_entry,
            "type": type_dropdown,
            "pk": pk_var,
        }
        self.column_rows.append(row_info)

    def _remove_column_row(self, row_info):
        if len(self.column_rows) <= 1:
            self.error_label.configure(text="Table must have at least one column")
            return
        row_info["frame"].destroy()
        self.column_rows.remove(row_info)

    def _do_create(self):
        tname = self.table_name_entry.get().strip()
        if not tname:
            self.error_label.configure(text="Please specify table name")
            return

        columns: List[Column] = []
        pk_count = 0

        for row in self.column_rows:
            cname = row["name"].get().strip()
            ctype = row["type"].get().strip()
            is_pk = row["pk"].get()

            if not cname:
                self.error_label.configure(text="Column name cannot be blank")
                return

            if is_pk:
                pk_count += 1

            col = Column(
                name=cname,
                data_type=ctype,
                is_primary_key=is_pk,
                is_nullable=not is_pk,
            )
            columns.append(col)

        if pk_count > 1:
            self.error_label.configure(text="Only 1 Primary Key column is allowed")
            return

        try:
            schema = Schema(columns)
            self.on_create(tname, schema)
            self.destroy()
        except Exception as e:
            self.error_label.configure(text=str(e))
