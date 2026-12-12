"""
MiniDB - GUI Views
Module: dashboard_view.py
Description: Main administrative dashboard with KPI metrics, Quick Actions,
and live operational feeds powered by custom Stack and Queue data structures.
"""

import customtkinter as ctk
from typing import Callable, Optional
from app.controller import AppController
from app.constants import (
    COLOR_BG_DARK,
    COLOR_SURFACE_DARK,
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_ACCENT,
    COLOR_SUCCESS,
    COLOR_CYAN,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
    FONT_CODE,
)
from gui.dialogs.create_database_dialog import CreateDatabaseDialog


class DashboardView(ctk.CTkFrame):
    """Modern administrative overview dashboard."""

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
        # 1. Top Header Banner
        # -------------------------------------------------------------
        header = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10, height=70)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 12))
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            title_box,
            text="MiniDB Database Management Dashboard",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Real-time DBMS metrics, custom DSA engine statistics, and recent activity feeds",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # Active Database pill badge
        self.active_db_badge = ctk.CTkLabel(
            header,
            text="Active DB: None",
            font=(FONT_FAMILY, 11, "bold"),
            text_color="#FFFFFF",
            fg_color="#334155",
            corner_radius=20,
            padx=14,
            pady=6,
        )
        self.active_db_badge.pack(side="right", padx=20, pady=18)

        # -------------------------------------------------------------
        # 2. KPI Cards & Quick Actions Row
        # -------------------------------------------------------------
        kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        kpi_row.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        kpi_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.card_total_dbs = self._create_kpi_card(kpi_row, 0, "📁 Total Databases", "0", COLOR_PRIMARY)
        self.card_active_tables = self._create_kpi_card(kpi_row, 1, "📊 Active Tables", "0", COLOR_ACCENT)
        self.card_active_records = self._create_kpi_card(kpi_row, 2, "📝 Total Records", "0", COLOR_CYAN)
        self.card_query_count = self._create_kpi_card(kpi_row, 3, "⚡ Queries Executed", "0", COLOR_SUCCESS)

        # -------------------------------------------------------------
        # 3. Main Split View: Operations Queue & Queries Stack
        # -------------------------------------------------------------
        split_row = ctk.CTkFrame(self, fg_color="transparent")
        split_row.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 16))
        split_row.grid_rowconfigure(0, weight=1)
        split_row.grid_columnconfigure(0, weight=6)
        split_row.grid_columnconfigure(1, weight=4)

        # Left Panel: Recent Operations (Queue)
        left_panel = ctk.CTkFrame(split_row, fg_color=COLOR_CARD_DARK, corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        left_header = ctk.CTkFrame(left_panel, fg_color="transparent")
        left_header.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        ctk.CTkLabel(
            left_header,
            text="🔄 Live Transaction Feed (Custom Queue - FIFO)",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(side="left")

        self.ops_scroll = ctk.CTkScrollableFrame(left_panel, fg_color="#141B2D", corner_radius=8)
        self.ops_scroll.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 12))

        # Right Panel: Recent SQL Queries (Stack) + Quick Actions
        right_panel = ctk.CTkFrame(split_row, fg_color=COLOR_CARD_DARK, corner_radius=10)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        right_panel.grid_rowconfigure(2, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        # Quick Actions Box
        qa_box = ctk.CTkFrame(right_panel, fg_color="transparent")
        qa_box.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 8))

        ctk.CTkLabel(
            qa_box,
            text="🚀 Quick Actions",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 8))

        qa_btns = ctk.CTkFrame(qa_box, fg_color="transparent")
        qa_btns.pack(fill="x")

        ctk.CTkButton(
            qa_btns,
            text="+ New Database",
            font=(FONT_FAMILY, 10, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            height=30,
            command=self._on_create_db,
        ).pack(side="left", padx=(0, 6), expand=True, fill="x")

        ctk.CTkButton(
            qa_btns,
            text="🎓 CollegeDB Demo",
            font=(FONT_FAMILY, 10, "bold"),
            fg_color=COLOR_ACCENT,
            hover_color="#7C3AED",
            height=30,
            command=self._on_load_sample,
        ).pack(side="left", padx=6, expand=True, fill="x")

        ctk.CTkButton(
            qa_btns,
            text="⚡ Run SQL",
            font=(FONT_FAMILY, 10, "bold"),
            fg_color="#0D9488",
            hover_color="#0F766E",
            height=30,
            command=lambda: self.navigate("Query Editor"),
        ).pack(side="left", padx=(6, 0), expand=True, fill="x")

        # Query History Header
        qh_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        qh_header.grid(row=1, column=0, sticky="ew", padx=16, pady=(8, 4))

        ctk.CTkLabel(
            qh_header,
            text="🕒 Query History (Custom Stack - LIFO)",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(side="left")

        self.queries_scroll = ctk.CTkScrollableFrame(right_panel, fg_color="#141B2D", corner_radius=8)
        self.queries_scroll.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 12))

    def _create_kpi_card(self, parent, col: int, title: str, value: str, accent_color: str):
        card = ctk.CTkFrame(parent, fg_color=COLOR_CARD_DARK, corner_radius=10, height=85)
        card.grid(row=0, column=col, sticky="ew", padx=6 if col > 0 and col < 3 else (0 if col == 0 else (6, 0)))
        card.grid_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=(FONT_FAMILY, 11),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w", padx=14, pady=(10, 2))

        val_lbl = ctk.CTkLabel(
            card,
            text=value,
            font=(FONT_FAMILY, 22, "bold"),
            text_color=accent_color,
        )
        val_lbl.pack(anchor="w", padx=14)

        return val_lbl

    def refresh(self):
        """Refreshes all dashboard statistics and feeds from controller."""
        stats = self.controller.get_dashboard_stats()

        # Update Badge
        if self.controller.active_db:
            self.active_db_badge.configure(
                text=f"Active DB: {self.controller.active_db.name}",
                fg_color=COLOR_PRIMARY,
            )
        else:
            self.active_db_badge.configure(
                text="Active DB: None (Open DB)",
                fg_color="#475569",
            )

        # Update KPI Cards
        self.card_total_dbs.configure(text=str(stats["total_databases"]))
        self.card_active_tables.configure(text=str(stats["active_tables"]))
        self.card_active_records.configure(text=str(stats["active_records"]))
        self.card_query_count.configure(text=str(stats["query_history_count"]))

        # Populate Recent Operations from Custom Queue
        for w in self.ops_scroll.winfo_children():
            w.destroy()

        ops = self.controller.get_recent_operations()
        if not ops:
            ctk.CTkLabel(
                self.ops_scroll,
                text="No recent operations recorded in queue.",
                font=(FONT_FAMILY, 10),
                text_color=COLOR_TEXT_MUTED,
            ).pack(pady=20)
        else:
            # Display recent items
            for op in reversed(ops[-15:]):
                item_card = ctk.CTkFrame(self.ops_scroll, fg_color="#1E293B", corner_radius=6, height=36)
                item_card.pack(fill="x", pady=2, padx=2)

                status_color = COLOR_SUCCESS if op.get("status") == "SUCCESS" else (
                    "#38BDF8" if op.get("status") == "INFO" else "#EF4444"
                )

                # Status pill
                ctk.CTkLabel(
                    item_card,
                    text=f" {op.get('action', 'OP')} ",
                    font=(FONT_FAMILY, 9, "bold"),
                    text_color="#FFFFFF",
                    fg_color=status_color,
                    corner_radius=4,
                ).pack(side="left", padx=6, pady=4)

                # Message
                ctk.CTkLabel(
                    item_card,
                    text=op.get("message", ""),
                    font=(FONT_FAMILY, 10),
                    text_color=COLOR_TEXT_PRIMARY,
                ).pack(side="left", padx=4)

                # Timestamp
                ctk.CTkLabel(
                    item_card,
                    text=op.get("time", ""),
                    font=(FONT_FAMILY, 9),
                    text_color=COLOR_TEXT_MUTED,
                ).pack(side="right", padx=8)

        # Populate Recent Queries from Custom Stack
        for w in self.queries_scroll.winfo_children():
            w.destroy()

        queries = self.controller.get_recent_queries()
        if not queries:
            ctk.CTkLabel(
                self.queries_scroll,
                text="No queries executed yet.",
                font=(FONT_FAMILY, 10),
                text_color=COLOR_TEXT_MUTED,
            ).pack(pady=20)
        else:
            for q in queries[:10]:
                q_btn = ctk.CTkButton(
                    self.queries_scroll,
                    text=q if len(q) < 45 else q[:42] + "...",
                    font=(FONT_CODE, 10),
                    fg_color="#1E293B",
                    hover_color="#2D3B4F",
                    anchor="w",
                    height=28,
                    command=lambda sql=q: self._open_query_in_editor(sql),
                )
                q_btn.pack(fill="x", pady=2, padx=2)

    def _open_query_in_editor(self, sql: str):
        # Dispatch to query editor
        self.controller._notify("LOAD_SQL", sql)
        self.navigate("Query Editor")

    def _on_create_db(self):
        CreateDatabaseDialog(self.winfo_toplevel(), on_create=self._handle_create_db)

    def _handle_create_db(self, name: str, desc: str):
        self.controller.create_database(name, desc)
        self.refresh()

    def _on_load_sample(self):
        self.controller.create_sample_database()
        self.refresh()
