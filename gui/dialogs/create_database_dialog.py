"""
MiniDB - GUI Dialogs
Module: create_database_dialog.py
Description: Modal dialog for creating a new database.
"""

import customtkinter as ctk
from typing import Callable, Optional
from app.constants import (
    COLOR_BG_DARK,
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    FONT_FAMILY,
)


class CreateDatabaseDialog(ctk.CTkToplevel):
    """Modal for creating a new database."""

    def __init__(self, parent, on_create: Callable[[str, str], None]):
        super().__init__(parent)
        self.title("Create Database")
        self.geometry("450x300")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_DARK)
        self.on_create = on_create

        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self.center_window(parent)

    def center_window(self, parent):
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_x()
        py = parent.winfo_y()
        w, h = 450, 300
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        card = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=12)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            card,
            text="📁 Create New Database",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w", padx=20, pady=(16, 4))

        ctk.CTkLabel(
            card,
            text="Enter database name and optional academic description.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w", padx=20, pady=(0, 16))

        # DB Name
        ctk.CTkLabel(card, text="Database Name *", font=(FONT_FAMILY, 11, "bold"), text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(0, 4))
        self.name_entry = ctk.CTkEntry(card, placeholder_text="e.g. UniversityDB", height=34, font=(FONT_FAMILY, 11))
        self.name_entry.pack(fill="x", padx=20, pady=(0, 12))
        self.name_entry.focus()

        # Description
        ctk.CTkLabel(card, text="Description", font=(FONT_FAMILY, 11), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w", padx=20, pady=(0, 4))
        self.desc_entry = ctk.CTkEntry(card, placeholder_text="e.g. Student records and grades", height=34, font=(FONT_FAMILY, 11))
        self.desc_entry.pack(fill="x", padx=20, pady=(0, 16))

        # Error label
        self.error_label = ctk.CTkLabel(card, text="", font=(FONT_FAMILY, 10), text_color="#EF4444")
        self.error_label.pack(anchor="w", padx=20, pady=(0, 8))

        # Buttons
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

        ctk.CTkButton(
            btn_row,
            text="Create Database",
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=150,
            command=self._do_create,
        ).pack(side="right")

    def _do_create(self):
        name = self.name_entry.get().strip()
        desc = self.desc_entry.get().strip()

        if not name:
            self.error_label.configure(text="Database name cannot be empty")
            return

        try:
            self.on_create(name, desc)
            self.destroy()
        except Exception as e:
            self.error_label.configure(text=str(e))
