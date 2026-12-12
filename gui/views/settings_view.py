"""
MiniDB - GUI Views
Module: settings_view.py
Description: Configuration panel, storage directory viewer, sample data generator, and database backup.
"""

import os
import customtkinter as ctk
from typing import Callable
from app.controller import AppController
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
    FONT_CODE,
)


class SettingsView(ctk.CTkFrame):
    """Settings, backup, and sample generation interface."""

    def __init__(self, master, controller: AppController, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.navigate = nav_callback

        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10, height=65)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 12))
        header.grid_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            title_box,
            text="⚙️ Application Settings & Tools",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Storage paths, academic demo generators, database backups, and UI appearance.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # Scrollable Settings Container
        settings_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        settings_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))

        # -------------------------------------------------------------
        # Section 1: Data Storage Directory
        # -------------------------------------------------------------
        s1 = self._create_card(settings_scroll, "📁 Storage Configuration", "Persistent local filesystem directory where JSON database files are saved.")

        storage_path = self.controller.storage.base_dir
        path_box = ctk.CTkFrame(s1, fg_color="#202327", corner_radius=6)
        path_box.pack(fill="x", padx=16, pady=(4, 12))

        ctk.CTkLabel(
            path_box,
            text=storage_path,
            font=(FONT_CODE, 10),
            text_color="#A6E22E",
        ).pack(side="left", padx=12, pady=10)

        ctk.CTkButton(
            path_box,
            text="Open Folder",
            font=(FONT_FAMILY, 10),
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=90,
            height=28,
            command=lambda: os.startfile(storage_path) if os.name == "nt" else None,
        ).pack(side="right", padx=12)

        # -------------------------------------------------------------
        # Section 2: Sample Academic Database Generator
        # -------------------------------------------------------------
        s2 = self._create_card(settings_scroll, "🎓 Academic Dataset Generator", "Generate ready-to-present sample data for practical viva and demo presentations.")

        s2_row = ctk.CTkFrame(s2, fg_color="transparent")
        s2_row.pack(fill="x", padx=16, pady=(4, 12))

        ctk.CTkLabel(
            s2_row,
            text="Creates 'CollegeDB' featuring Students and Courses tables with realistic schema, PKs, and BST index.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(side="left")

        self.sample_btn = ctk.CTkButton(
            s2_row,
            text="Generate CollegeDB",
            font=(FONT_FAMILY, 10, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=150,
            height=30,
            command=self._generate_sample,
        )
        self.sample_btn.pack(side="right")

        self.sample_status = ctk.CTkLabel(s2, text="", font=(FONT_FAMILY, 10), text_color=COLOR_SUCCESS)
        self.sample_status.pack(anchor="w", padx=16, pady=(0, 8))

        # -------------------------------------------------------------
        # Section 3: Appearance & Theme
        # -------------------------------------------------------------
        s3 = self._create_card(settings_scroll, "🎨 User Interface Theme", "CustomTkinter theme configuration.")

        s3_row = ctk.CTkFrame(s3, fg_color="transparent")
        s3_row.pack(fill="x", padx=16, pady=(4, 12))

        ctk.CTkLabel(
            s3_row,
            text="Professional Dark Navy aesthetic with Slate Cards and Indigo / Violet accents.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(side="left")

        self.theme_menu = ctk.CTkOptionMenu(
            s3_row,
            values=["Dark (Recommended)", "Light", "System"],
            width=150,
            height=30,
            fg_color="#3A4047",
            command=self._change_theme,
        )
        self.theme_menu.pack(side="right")

    def _create_card(self, parent, title: str, subtitle: str) -> ctk.CTkFrame:
        card = ctk.CTkFrame(parent, fg_color=COLOR_CARD_DARK, corner_radius=10)
        card.pack(fill="x", pady=6)

        ctk.CTkLabel(
            card,
            text=title,
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w", padx=16, pady=(12, 2))

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(0, 8))

        return card

    def _generate_sample(self):
        self.controller.create_sample_database()
        self.sample_status.configure(text="✅ CollegeDB successfully generated! Switched to active database.")

    def _change_theme(self, choice: str):
        if "Dark" in choice:
            ctk.set_appearance_mode("dark")
        elif "Light" in choice:
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("system")
