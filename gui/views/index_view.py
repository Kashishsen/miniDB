"""
MiniDB - GUI Views
Module: index_view.py
Description: Index management interface (Create, Drop, Rebuild, and Inspect Hash & BST indexes).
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
    COLOR_ACCENT,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
    SUPPORTED_INDEX_TYPES,
)
from gui.dialogs.confirm_dialog import ConfirmDialog
from indexing.index_manager import IndexType


class IndexView(ctk.CTkFrame):
    """Index administration and diagnostics panel."""

    def __init__(self, master, controller: AppController, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.navigate = nav_callback

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # -------------------------------------------------------------
        # 1. Header Toolbar
        # -------------------------------------------------------------
        header = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10, height=65)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 12))
        header.grid_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            title_box,
            text="⚡ Index Management & Acceleration",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Maintain Hash Indexes (O(1) Separate Chaining) and BST Indexes (O(log N) Binary Search Tree).",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # -------------------------------------------------------------
        # 2. Index Creation Controls Card
        # -------------------------------------------------------------
        card = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10)
        card.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=14)

        # Table selector
        t_box = ctk.CTkFrame(row, fg_color="transparent")
        t_box.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(t_box, text="Table", font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w")
        self.table_menu = ctk.CTkOptionMenu(
            t_box,
            values=["None"],
            width=140,
            height=32,
            fg_color="#262A2F",
            command=self._on_table_selected,
        )
        self.table_menu.pack()

        # Column selector
        c_box = ctk.CTkFrame(row, fg_color="transparent")
        c_box.pack(side="left", padx=12)
        ctk.CTkLabel(c_box, text="Column", font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w")
        self.col_menu = ctk.CTkOptionMenu(c_box, values=["None"], width=140, height=32, fg_color="#262A2F")
        self.col_menu.pack()

        # Index Type selector
        i_box = ctk.CTkFrame(row, fg_color="transparent")
        i_box.pack(side="left", padx=12)
        ctk.CTkLabel(i_box, text="Index Type", font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w")
        self.type_menu = ctk.CTkOptionMenu(
            i_box,
            values=["HASH (O(1) Equality)", "BST (O(log N) Ordered/Range)"],
            width=200,
            height=32,
            fg_color="#262A2F",
        )
        self.type_menu.pack()

        # Action Buttons
        b_box = ctk.CTkFrame(row, fg_color="transparent")
        b_box.pack(side="right")
        ctk.CTkLabel(b_box, text=" ", font=(FONT_FAMILY, 10)).pack()

        ctk.CTkButton(
            b_box,
            text="+ Create Index",
            font=(FONT_FAMILY, 11, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=120,
            height=32,
            command=self._on_create_index,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            b_box,
            text="🔄 Rebuild All",
            font=(FONT_FAMILY, 10),
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=100,
            height=32,
            command=self._on_rebuild_indexes,
        ).pack(side="left", padx=4)

        # -------------------------------------------------------------
        # 3. Main Split View: Existing Indexes List + Educational Card
        # -------------------------------------------------------------
        split_row = ctk.CTkFrame(self, fg_color="transparent")
        split_row.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 16))
        split_row.grid_rowconfigure(0, weight=1)
        split_row.grid_columnconfigure(0, weight=7)
        split_row.grid_columnconfigure(1, weight=3)

        # Left: Active Indexes List
        left_panel = ctk.CTkFrame(split_row, fg_color=COLOR_CARD_DARK, corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            left_panel,
            text="📋 Registered Indexes on Table",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w", padx=16, pady=12)

        self.index_scroll = ctk.CTkScrollableFrame(left_panel, fg_color="#202327", corner_radius=8)
        self.index_scroll.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 14))

        # Right: Academic Viva Notes
        right_panel = ctk.CTkFrame(split_row, fg_color=COLOR_CARD_DARK, corner_radius=10)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(
            right_panel,
            text="🎓 Viva Academic Notes",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w", padx=16, pady=12)

        notes_scroll = ctk.CTkScrollableFrame(right_panel, fg_color="#202327", corner_radius=8)
        notes_scroll.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        viva_info = [
            ("Hash Index", "Built on custom HashTable with Separate Chaining.\nAverage lookup: O(1).\nIdeal for: Exact equality comparisons (WHERE id = 101).\nDoes not support range queries."),
            ("BST Index", "Built on custom Binary Search Tree.\nAverage lookup: O(log N).\nSupports: Range queries (WHERE gpa BETWEEN 3.5 AND 4.0, <, >) and ordered scans."),
            ("Rebuild Index", "Clears tree/table structures and re-inserts all existing records to rebalance BST nodes or recalculate hash bucket distributions."),
            ("Primary Key", "MiniDB automatically provisions a Hash Index on primary keys for O(1) duplicate checks."),
        ]

        for title, desc in viva_info:
            box = ctk.CTkFrame(notes_scroll, fg_color="#262A2F", corner_radius=6)
            box.pack(fill="x", pady=4, padx=2)
            ctk.CTkLabel(box, text=f"📌 {title}", font=(FONT_FAMILY, 10, "bold"), text_color="#A6E22E").pack(anchor="w", padx=10, pady=(6, 2))
            ctk.CTkLabel(box, text=desc, font=(FONT_FAMILY, 9), text_color=COLOR_TEXT_SECONDARY, justify="left", wraplength=220).pack(anchor="w", padx=10, pady=(0, 8))

    def refresh(self):
        """Refreshes table dropdown and registered indexes list."""
        active_db = self.controller.active_db
        if not active_db:
            self.table_menu.configure(values=["No DB Open"])
            self.table_menu.set("No DB Open")
            self.col_menu.configure(values=["None"])
            self._render_empty("Please open a database first.")
            return

        tables = active_db.list_tables()
        if not tables:
            self.table_menu.configure(values=["No Tables"])
            self.table_menu.set("No Tables")
            self.col_menu.configure(values=["None"])
            self._render_empty("No tables created in active database.")
            return

        self.table_menu.configure(values=tables)
        current = self.table_menu.get()
        if current not in tables:
            self.table_menu.set(tables[0])
            self._on_table_selected(tables[0])
        else:
            self._load_indexes_for_table(current)

    def _on_table_selected(self, tname: str):
        table = self.controller.get_table(tname)
        if not table:
            return
        cols = table.schema.column_names()
        self.col_menu.configure(values=cols)
        if cols:
            self.col_menu.set(cols[0])
        self._load_indexes_for_table(tname)

    def _render_empty(self, msg: str):
        for w in self.index_scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.index_scroll,
            text=msg,
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_MUTED,
        ).pack(pady=20)

    def _load_indexes_for_table(self, tname: str):
        table = self.controller.get_table(tname)
        if not table:
            return

        for w in self.index_scroll.winfo_children():
            w.destroy()

        indexes = table.index_manager.list_indexes()
        if not indexes:
            self._render_empty(f"No indexes defined on table '{table.name}'.")
            return

        for idx in indexes:
            col_name = idx["column"]
            itype = idx["type"]
            size = idx["size"]

            card = ctk.CTkFrame(self.index_scroll, fg_color="#262A2F", corner_radius=8, height=65)
            card.pack(fill="x", pady=4, padx=2)

            info_box = ctk.CTkFrame(card, fg_color="transparent")
            info_box.pack(side="left", padx=14, pady=10)

            title_row = ctk.CTkFrame(info_box, fg_color="transparent")
            title_row.pack(anchor="w")

            ctk.CTkLabel(
                title_row,
                text=f"Index on '{col_name}'",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=COLOR_TEXT_PRIMARY,
            ).pack(side="left")

            badge_color = COLOR_PRIMARY if itype == "HASH" else COLOR_ACCENT
            ctk.CTkLabel(
                title_row,
                text=f" {itype} ",
                font=(FONT_FAMILY, 9, "bold"),
                text_color="#FFFFFF",
                fg_color=badge_color,
                corner_radius=4,
            ).pack(side="left", padx=8)

            ctk.CTkLabel(
                info_box,
                text=f"Distinct Indexed Keys: {size}   |   Status: Active & Synchronized",
                font=(FONT_FAMILY, 9),
                text_color=COLOR_TEXT_SECONDARY,
            ).pack(anchor="w", pady=(2, 0))

            # Drop button
            ctk.CTkButton(
                card,
                text="Drop Index",
                font=(FONT_FAMILY, 10),
                fg_color="#3A4047",
                hover_color=COLOR_DANGER,
                width=85,
                height=28,
                command=lambda col=col_name: self._on_drop_index(tname, col),
            ).pack(side="right", padx=14)

    def _on_create_index(self):
        tname = self.table_menu.get()
        col = self.col_menu.get()
        type_str = "HASH" if "HASH" in self.type_menu.get() else "BST"

        table = self.controller.get_table(tname)
        if not table:
            return

        idx = table.index_manager.create_index(col, type_str)
        # Populate
        for rec in table.records:
            idx.add(rec.get(col), rec)

        self.controller.storage.save_table(self.controller.active_db.name, table)
        self.refresh()

    def _on_rebuild_indexes(self):
        tname = self.table_menu.get()
        table = self.controller.get_table(tname)
        if not table:
            return

        table.index_manager.rebuild_all(table.records.to_list())
        self.controller.storage.save_table(self.controller.active_db.name, table)
        self.refresh()

    def _on_drop_index(self, tname: str, col_name: str):
        ConfirmDialog(
            self.winfo_toplevel(),
            title="Drop Index",
            message=f"Are you sure you want to drop the index on column '{col_name}'?",
            confirm_text="Drop Index",
            on_confirm=lambda: self._handle_drop(tname, col_name),
        )

    def _handle_drop(self, tname: str, col_name: str):
        table = self.controller.get_table(tname)
        if table:
            table.index_manager.drop_index(col_name)
            self.controller.storage.save_table(self.controller.active_db.name, table)
            self.refresh()
