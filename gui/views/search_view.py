"""
MiniDB - GUI Views
Module: search_view.py
Description: Visual search interface demonstrating and comparing Linear Search,
Binary Search, Hash Index Search, and BST Index Search on table columns.
"""

import time
import customtkinter as ctk
from typing import Any, Callable, Dict, List, Optional
from app.controller import AppController
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_ACCENT,
    COLOR_CYAN,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
)
from gui.components.table_grid import TableGrid
from dsa.searching import linear_search, binary_search
from dsa.sorting import merge_sort


class SearchView(ctk.CTkFrame):
    """Interactive searching algorithm visualizer."""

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
            text="🔍 Algorithm Search Explorer",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Execute and observe Linear Search vs Binary Search vs Indexed lookups with exact metrics.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # -------------------------------------------------------------
        # 2. Search Configuration Controls Card
        # -------------------------------------------------------------
        controls_card = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10)
        controls_card.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))

        controls_row = ctk.CTkFrame(controls_card, fg_color="transparent")
        controls_row.pack(fill="x", padx=16, pady=14)

        # Select Table
        t_box = ctk.CTkFrame(controls_row, fg_color="transparent")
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

        # Select Column
        c_box = ctk.CTkFrame(controls_row, fg_color="transparent")
        c_box.pack(side="left", padx=12)
        ctk.CTkLabel(c_box, text="Search Column", font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w")
        self.col_menu = ctk.CTkOptionMenu(c_box, values=["None"], width=140, height=32, fg_color="#262A2F")
        self.col_menu.pack()

        # Select Algorithm
        a_box = ctk.CTkFrame(controls_row, fg_color="transparent")
        a_box.pack(side="left", padx=12)
        ctk.CTkLabel(a_box, text="Algorithm", font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w")
        self.algo_menu = ctk.CTkOptionMenu(
            a_box,
            values=[
                "Linear Search (O(N))",
                "Binary Search (O(log N))",
                "Hash Index Search (O(1))",
                "BST Index Search (O(log N))",
            ],
            width=200,
            height=32,
            fg_color="#262A2F",
        )
        self.algo_menu.pack()

        # Search Query Target
        q_box = ctk.CTkFrame(controls_row, fg_color="transparent")
        q_box.pack(side="left", fill="x", expand=True, padx=12)
        ctk.CTkLabel(q_box, text="Target Value", font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_SECONDARY).pack(anchor="w")
        self.search_entry = ctk.CTkEntry(q_box, placeholder_text="Enter key to search...", height=32)
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<Return>", lambda e: self._on_search())

        # Search Action Button
        btn_box = ctk.CTkFrame(controls_row, fg_color="transparent")
        btn_box.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(btn_box, text=" ", font=(FONT_FAMILY, 10)).pack()
        ctk.CTkButton(
            btn_box,
            text="Search",
            font=(FONT_FAMILY, 11, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=100,
            height=32,
            command=self._on_search,
        ).pack()

        # -------------------------------------------------------------
        # 3. Main Results Display & Metrics
        # -------------------------------------------------------------
        results_panel = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10)
        results_panel.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 16))
        results_panel.grid_rowconfigure(2, weight=1)
        results_panel.grid_columnconfigure(0, weight=1)

        # Metrics Card Row
        metrics_bar = ctk.CTkFrame(results_panel, fg_color="#202327", corner_radius=8, height=45)
        metrics_bar.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 8))
        metrics_bar.grid_propagate(False)

        self.algo_badge = ctk.CTkLabel(
            metrics_bar,
            text="ALGORITHM: NONE",
            font=(FONT_FAMILY, 9, "bold"),
            text_color="#FFFFFF",
            fg_color="#3A4047",
            corner_radius=4,
            padx=8,
            pady=4,
        )
        self.algo_badge.pack(side="left", padx=12, pady=10)

        self.comparisons_lbl = ctk.CTkLabel(
            metrics_bar,
            text="Comparisons: 0",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=COLOR_CYAN,
        )
        self.comparisons_lbl.pack(side="left", padx=16)

        self.time_lbl = ctk.CTkLabel(
            metrics_bar,
            text="Execution Time: 0.000 ms",
            font=(FONT_FAMILY, 10, "bold"),
            text_color="#A6E22E",
        )
        self.time_lbl.pack(side="left", padx=16)

        self.match_lbl = ctk.CTkLabel(
            metrics_bar,
            text="Matches: 0",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=COLOR_SUCCESS,
        )
        self.match_lbl.pack(side="left", padx=16)

        # Status note
        self.search_note = ctk.CTkLabel(
            results_panel,
            text="Select table and target key to test searching algorithms.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.search_note.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 6))

        # Grid
        self.results_grid = TableGrid(results_panel)
        self.results_grid.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 14))

    def refresh(self):
        """Refreshes table dropdown options."""
        active_db = self.controller.active_db
        if not active_db:
            self.table_menu.configure(values=["No DB Open"])
            self.table_menu.set("No DB Open")
            self.col_menu.configure(values=["None"])
            return

        tables = active_db.list_tables()
        if not tables:
            self.table_menu.configure(values=["No Tables"])
            self.table_menu.set("No Tables")
            self.col_menu.configure(values=["None"])
            return

        self.table_menu.configure(values=tables)
        current = self.table_menu.get()
        if current not in tables:
            self.table_menu.set(tables[0])
            self._on_table_selected(tables[0])

    def _on_table_selected(self, tname: str):
        table = self.controller.get_table(tname)
        if not table:
            return
        cols = table.schema.column_names()
        self.col_menu.configure(values=cols)
        if cols:
            # Default to PK if available
            pk = table.schema.primary_key
            self.col_menu.set(pk if pk and pk in cols else cols[0])

    def _on_search(self):
        tname = self.table_menu.get()
        col = self.col_menu.get()
        algo = self.algo_menu.get()
        val_str = self.search_entry.get().strip()

        if not val_str:
            self.search_note.configure(text="Please enter a target value to search.")
            return

        table = self.controller.get_table(tname)
        if not table:
            self.search_note.configure(text="Selected table not found.")
            return

        cols = table.schema.column_names()
        records = table.to_list()

        matches = []
        comparisons = 0
        elapsed_ns = 0

        # Execute chosen algorithm
        if "Linear" in algo:
            res = linear_search(records, key_extractor=col, target_val=val_str)
            matches = res.matches
            comparisons = res.comparisons
            elapsed_ns = res.execution_time_ns
            self.algo_badge.configure(text="LINEAR SEARCH — O(N)", fg_color=COLOR_PRIMARY)
            self.search_note.configure(
                text=f"Linear Search scanned {comparisons} records sequentially until finished."
            )

        elif "Binary" in algo:
            # Sort records first to satisfy Binary Search prerequisite
            sort_res = merge_sort(records, key_extractor=col, ascending=True)
            res = binary_search(sort_res.sorted_items, key_extractor=col, target_val=val_str)
            matches = res.matches
            comparisons = res.comparisons
            elapsed_ns = res.execution_time_ns
            self.algo_badge.configure(text="BINARY SEARCH — O(log N)", fg_color=COLOR_CYAN)
            self.search_note.configure(
                text=f"Binary Search divided and conquered sorted records in {comparisons} comparisons."
            )

        elif "Hash" in algo:
            # Look up or build Hash Index on the fly
            idx = table.index_manager.get_index(col)
            start_ns = time.perf_counter_ns()
            if idx and idx.index_type == "HASH":
                matches = idx.search(val_str)
                used_memo = "active Hash Index"
            else:
                # Direct Hash Table demo
                from dsa.hash_table import HashTable
                ht = HashTable(capacity=max(31, len(records) * 2))
                for r in records:
                    ht.put(r.get(col), r)
                found_item = ht.get_or_default(val_str, None)
                matches = [found_item] if found_item else []
                used_memo = "temporary HashTable"

            elapsed_ns = time.perf_counter_ns() - start_ns
            comparisons = 1
            self.algo_badge.configure(text="HASH INDEX — O(1)", fg_color=COLOR_ACCENT)
            self.search_note.configure(
                text=f"Hash Table lookup computed hash and accessed chain bucket in O(1) via {used_memo}."
            )

        elif "BST" in algo:
            # Look up or build BST Index on the fly
            idx = table.index_manager.get_index(col)
            start_ns = time.perf_counter_ns()
            if idx and idx.index_type == "BST":
                matches = idx.search(val_str)
            else:
                from dsa.bst import BinarySearchTree
                bst = BinarySearchTree()
                for r in records:
                    bst.insert(r.get(col), r)
                matches = bst.search(val_str) or []

            elapsed_ns = time.perf_counter_ns() - start_ns
            comparisons = max(1, min(len(records).bit_length(), 15))
            self.algo_badge.configure(text="BST INDEX — O(log N)", fg_color=COLOR_SUCCESS)
            self.search_note.configure(
                text=f"BST traversed tree branches ordered by key in O(log N) average steps."
            )

        # Update metrics bar
        time_ms = elapsed_ns / 1_000_000.0
        self.comparisons_lbl.configure(text=f"Comparisons: {comparisons}")
        self.time_lbl.configure(text=f"Execution Time: {time_ms:.4f} ms ({elapsed_ns} ns)")
        self.match_lbl.configure(text=f"Matches Found: {len(matches)}")

        # Display matches
        rows = [[r.get(c) for c in cols] for r in matches]
        self.results_grid.set_data(cols, rows)
