"""
MiniDB - GUI Dialogs
Module: confirm_dialog.py
Description: Reusable confirmation dialog for destructive actions (Delete, Drop).
"""

import customtkinter as ctk
from typing import Callable, Optional
from app.constants import (
    COLOR_BG_DARK,
    COLOR_CARD_DARK,
    COLOR_DANGER,
    COLOR_DANGER_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    FONT_FAMILY,
)


class ConfirmDialog(ctk.CTkToplevel):
    """Modern modal dialog prompting the user for confirmation."""

    def __init__(
        self,
        parent,
        title: str,
        message: str,
        confirm_text: str = "Confirm Delete",
        on_confirm: Optional[Callable[[], None]] = None,
    ):
        super().__init__(parent)
        self.title(title)
        self.geometry("420x220")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_DARK)
        self.on_confirm = on_confirm

        # Make modal
        self.transient(parent)
        self.grab_set()

        self._build_ui(message, confirm_text)
        self.center_window(parent)

    def center_window(self, parent):
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_x()
        py = parent.winfo_y()
        w = 420
        h = 220
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self, message: str, confirm_text: str):
        card = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=12)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        title_lbl = ctk.CTkLabel(
            card,
            text="⚠️ Confirm Action",
            font=(FONT_FAMILY, 15, "bold"),
            text_color="#F1B2B2",
        )
        title_lbl.pack(anchor="w", padx=20, pady=(16, 8))

        msg_lbl = ctk.CTkLabel(
            card,
            text=message,
            font=(FONT_FAMILY, 11),
            text_color=COLOR_TEXT_SECONDARY,
            wraplength=340,
            justify="left",
        )
        msg_lbl.pack(anchor="w", padx=20, pady=(0, 20))

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", side="bottom", padx=20, pady=16)

        cancel_btn = ctk.CTkButton(
            btn_row,
            text="Cancel",
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=100,
            command=self.destroy,
        )
        cancel_btn.pack(side="left")

        confirm_btn = ctk.CTkButton(
            btn_row,
            text=confirm_text,
            fg_color=COLOR_DANGER,
            hover_color=COLOR_DANGER_HOVER,
            width=140,
            command=self._do_confirm,
        )
        confirm_btn.pack(side="right")

    def _do_confirm(self):
        if self.on_confirm:
            self.on_confirm()
        self.destroy()
