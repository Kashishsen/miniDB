"""
MiniDB - GUI Views
Module: database_view.py
Description: Database management panel (Create, Open, Close, Delete, and List databases).
"""

import customtkinter as ctk
from typing import Callable
from app.controller import AppController
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_CARD_HOVER,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_DANGER,
    COLOR_DANGER_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
)
from gui.dialogs.create_database_dialog import CreateDatabaseDialog
from gui.dialogs.confirm_dialog import ConfirmDialog


class DatabaseView(ctk.CTkFrame):
    """Database management screen."""

    def __init__(self, master, controller: AppController, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.navigate = nav_callback

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header toolbar
        header = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10, height=65)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 12))
        header.grid_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            title_box,
            text="📁 Databases Explorer",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Manage database instances, switch active connection, or create new schemas.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # Action Buttons
        btn_box = ctk.CTkFrame(header, fg_color="transparent")
        btn_box.pack(side="right", padx=20, pady=14)

        ctk.CTkButton(
            btn_box,
            text="🔄 Refresh",
            font=(FONT_FAMILY, 11),
            fg_color="#334155",
            hover_color="#475569",
            width=90,
            height=32,
            command=self.refresh,
        ).pack(side="left", padx=(0, 8))

        self.close_db_btn = ctk.CTkButton(
            btn_box,
            text="Close Active DB",
            font=(FONT_FAMILY, 11),
            fg_color="#475569",
            hover_color="#64748B",
            width=120,
            height=32,
            command=self._on_close_active_db,
        )
        self.close_db_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_box,
            text="+ Create Database",
            font=(FONT_FAMILY, 11, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=140,
            height=32,
            command=self._on_create_db_dialog,
        ).pack(side="left")

        # Main scrollable card grid
        self.cards_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.cards_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))

    def refresh(self):
        """Reloads all database cards from disk."""
        for w in self.cards_scroll.winfo_children():
            w.destroy()

        active_db = self.controller.active_db
        if active_db:
            self.close_db_btn.configure(state="normal")
        else:
            self.close_db_btn.configure(state="disabled")

        dbs = self.controller.list_databases()

        if not dbs:
            empty_card = ctk.CTkFrame(self.cards_scroll, fg_color=COLOR_CARD_DARK, corner_radius=10)
            empty_card.pack(fill="x", pady=20, padx=10)

            ctk.CTkLabel(
                empty_card,
                text="No databases found on disk.",
                font=(FONT_FAMILY, 14, "bold"),
                text_color=COLOR_TEXT_PRIMARY,
            ).pack(pady=(30, 6))

            ctk.CTkLabel(
                empty_card,
                text="Click '+ Create Database' above or load the sample CollegeDB to get started.",
                font=(FONT_FAMILY, 11),
                text_color=COLOR_TEXT_SECONDARY,
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                empty_card,
                text="🎓 Load CollegeDB Sample",
                font=(FONT_FAMILY, 11, "bold"),
                fg_color=COLOR_PRIMARY,
                width=180,
                command=self._load_sample,
            ).pack(pady=(0, 30))
            return

        for db_info in dbs:
            db_name = db_info["name"]
            is_active = (active_db is not None and active_db.name.lower() == db_name.lower())

            card = ctk.CTkFrame(
                self.cards_scroll,
                fg_color="#1E293B" if not is_active else "#1E294B",
                border_width=2 if is_active else 1,
                border_color=COLOR_PRIMARY if is_active else "#334155",
                corner_radius=10,
                height=100,
            )
            card.pack(fill="x", pady=6, padx=4)
            card.grid_columnconfigure(0, weight=1)

            # Left Info
            info_col = ctk.CTkFrame(card, fg_color="transparent")
            info_col.pack(side="left", padx=18, pady=12)

            name_row = ctk.CTkFrame(info_col, fg_color="transparent")
            name_row.pack(anchor="w")

            ctk.CTkLabel(
                name_row,
                text=db_name,
                font=(FONT_FAMILY, 15, "bold"),
                text_color=COLOR_TEXT_PRIMARY,
            ).pack(side="left")

            if is_active:
                ctk.CTkLabel(
                    name_row,
                    text=" ● ACTIVE ",
                    font=(FONT_FAMILY, 9, "bold"),
                    text_color="#FFFFFF",
                    fg_color=COLOR_SUCCESS,
                    corner_radius=4,
                ).pack(side="left", padx=10)

            desc = db_info.get("description") or "No description provided."
            ctk.CTkLabel(
                info_col,
                text=desc,
                font=(FONT_FAMILY, 10),
                text_color=COLOR_TEXT_SECONDARY,
            ).pack(anchor="w", pady=(2, 4))

            meta_text = f"📊 Tables: {db_info['table_count']}   |   📝 Total Records: {db_info['record_count']}   |   📅 Created: {db_info['created_at']}"
            ctk.CTkLabel(
                info_col,
                text=meta_text,
                font=(FONT_FAMILY, 9),
                text_color=COLOR_TEXT_MUTED,
            ).pack(anchor="w")

            # Right Actions
            action_col = ctk.CTkFrame(card, fg_color="transparent")
            action_col.pack(side="right", padx=18, pady=16)

            if not is_active:
                ctk.CTkButton(
                    action_col,
                    text="Open DB",
                    font=(FONT_FAMILY, 10, "bold"),
                    fg_color=COLOR_PRIMARY,
                    hover_color=COLOR_PRIMARY_HOVER,
                    width=85,
                    height=30,
                    command=lambda name=db_name: self._on_open_db(name),
                ).pack(side="left", padx=4)
            else:
                ctk.CTkButton(
                    action_col,
                    text="View Tables ➔",
                    font=(FONT_FAMILY, 10, "bold"),
                    fg_color=COLOR_SUCCESS,
                    hover_color="#059669",
                    width=100,
                    height=30,
                    command=lambda: self.navigate("Tables"),
                ).pack(side="left", padx=4)

            ctk.CTkButton(
                action_col,
                text="Delete",
                font=(FONT_FAMILY, 10),
                fg_color="#334155",
                hover_color=COLOR_DANGER,
                width=75,
                height=30,
                command=lambda name=db_name: self._on_delete_db(name),
            ).pack(side="left", padx=4)

    def _on_open_db(self, name: str):
        self.controller.open_database(name)
        self.refresh()

    def _on_close_active_db(self):
        self.controller.close_database()
        self.refresh()

    def _on_delete_db(self, name: str):
        ConfirmDialog(
            self.winfo_toplevel(),
            title="Delete Database",
            message=f"Are you sure you want to permanently delete database '{name}' and all its tables from disk?",
            confirm_text="Delete Database",
            on_confirm=lambda: self._handle_delete(name),
        )

    def _handle_delete(self, name: str):
        self.controller.delete_database(name)
        self.refresh()

    def _on_create_db_dialog(self):
        CreateDatabaseDialog(self.winfo_toplevel(), on_create=self._handle_create_db)

    def _handle_create_db(self, name: str, desc: str):
        self.controller.create_database(name, desc)
        self.refresh()

    def _load_sample(self):
        self.controller.create_sample_database()
        self.refresh()
