"""
MiniDB - GUI Dialogs
Module: record_dialog.py
Description: Dynamic form dialog for inserting and updating table records.
"""

import customtkinter as ctk
from typing import Any, Callable, Dict, Optional
from core.table import Table
from app.constants import (
    COLOR_BG_DARK,
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    FONT_FAMILY,
)


class RecordDialog(ctk.CTkToplevel):
    """Dynamic form dialog adapting to the columns of any table schema."""

    def __init__(
        self,
        parent,
        table: Table,
        existing_record: Optional[Dict[str, Any]] = None,
        on_save: Optional[Callable[[Dict[str, Any]], None]] = None,
    ):
        super().__init__(parent)
        self.table = table
        self.existing_record = existing_record
        self.on_save = on_save
        self.is_edit_mode = existing_record is not None

        title_text = f"Edit Record ({table.name})" if self.is_edit_mode else f"Insert Record into {table.name}"
        self.title(title_text)

        # Dynamic height based on column count
        col_count = len(table.schema.columns)
        calculated_height = min(600, max(300, 160 + col_count * 52))
        self.geometry(f"480x{calculated_height}")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_DARK)

        self.transient(parent)
        self.grab_set()

        self.field_entries: Dict[str, ctk.CTkEntry] = {}
        self._build_ui()
        self.center_window(parent, 480, calculated_height)

    def center_window(self, parent, w, h):
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_x()
        py = parent.winfo_y()
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        card = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=12)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        header_text = f"✏️ Edit Record" if self.is_edit_mode else f"➕ Insert New Record"
        ctk.CTkLabel(
            card,
            text=f"{header_text} — {self.table.name}",
            font=(FONT_FAMILY, 15, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w", padx=20, pady=(16, 2))

        ctk.CTkLabel(
            card,
            text="Enter values corresponding to each schema column data type.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w", padx=20, pady=(0, 12))

        # Scrollable form container
        form_scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        form_scroll.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        for col in self.table.schema.columns:
            field_box = ctk.CTkFrame(form_scroll, fg_color="transparent")
            field_box.pack(fill="x", pady=4)

            label_text = f"{col.name} ({col.data_type})"
            if col.is_primary_key:
                label_text += " [PRIMARY KEY]"
            elif not col.is_nullable:
                label_text += " *"

            lbl = ctk.CTkLabel(
                field_box,
                text=label_text,
                font=(FONT_FAMILY, 10, "bold" if col.is_primary_key else "normal"),
                text_color="#93C5FD" if col.is_primary_key else COLOR_TEXT_PRIMARY,
            )
            lbl.pack(anchor="w", pady=(0, 2))

            entry = ctk.CTkEntry(
                field_box,
                placeholder_text=f"Enter {col.data_type.lower()} value...",
                height=32,
                font=(FONT_FAMILY, 11),
            )
            entry.pack(fill="x")

            # Pre-fill if editing
            if self.is_edit_mode and col.name in self.existing_record:
                val = self.existing_record[col.name]
                if val is not None:
                    entry.insert(0, str(val))
                # Disable changing PK if edit mode
                if col.is_primary_key:
                    entry.configure(state="disabled")

            self.field_entries[col.name] = entry

        # Error label
        self.error_label = ctk.CTkLabel(card, text="", font=(FONT_FAMILY, 10), text_color="#EF4444")
        self.error_label.pack(anchor="w", padx=20, pady=(0, 4))

        # Bottom Action Buttons
        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", side="bottom", padx=20, pady=16)

        ctk.CTkButton(
            btn_row,
            text="Cancel",
            fg_color="#334155",
            hover_color="#475569",
            width=100,
            command=self.destroy,
        ).pack(side="left")

        btn_text = "Save Changes" if self.is_edit_mode else "Insert Record"
        ctk.CTkButton(
            btn_row,
            text=btn_text,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=140,
            command=self._do_save,
        ).pack(side="right")

    def _do_save(self):
        raw_values: Dict[str, Any] = {}
        for col_name, entry in self.field_entries.items():
            val_text = entry.get().strip()
            # If empty string, pass None for nullable fields
            raw_values[col_name] = val_text if val_text != "" else None

        # If editing and PK was disabled, restore existing PK
        if self.is_edit_mode and self.table.schema.primary_key:
            pk_col = self.table.schema.primary_key
            raw_values[pk_col] = self.existing_record.get(pk_col)

        try:
            if self.on_save:
                self.on_save(raw_values)
            self.destroy()
        except Exception as e:
            self.error_label.configure(text=str(e))
