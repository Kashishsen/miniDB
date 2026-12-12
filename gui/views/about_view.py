"""
MiniDB - GUI Views
Module: about_view.py
Description: Academic documentation, architecture viewer, 3-member team role breakdown,
and comprehensive Viva Voce defense preparation guide.
"""

import customtkinter as ctk
from typing import Callable
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_ACCENT,
    COLOR_CYAN,
    COLOR_SUCCESS,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
    FONT_CODE,
    APP_NAME,
    APP_VERSION,
)


class AboutView(ctk.CTkFrame):
    """Academic project information and viva guide."""

    def __init__(self, master, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.navigate = nav_callback

        self._build_ui()

    def _build_ui(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=10, height=65)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 12))
        header.grid_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            title_box,
            text="ℹ️ About MiniDB & Academic Viva Guide",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Architecture specifications, 3-member division breakdown, and viva interview Q&A.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # Scrollable Content
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))

        # -------------------------------------------------------------
        # 1. Project Info Card
        # -------------------------------------------------------------
        card1 = ctk.CTkFrame(scroll, fg_color=COLOR_CARD_DARK, corner_radius=10)
        card1.pack(fill="x", pady=6)

        ctk.CTkLabel(card1, text=f"🎓 {APP_NAME} — Mini Database Management System (v{APP_VERSION})", font=(FONT_FAMILY, 14, "bold"), text_color=COLOR_PRIMARY).pack(anchor="w", padx=16, pady=(14, 4))
        desc_text = (
            "MiniDB is an educational relational DBMS developed for 2nd Year BCA (Bachelor of Computer Applications).\n"
            "It demonstrates how database engines function internally by connecting pure, from-scratch Data Structures and "
            "Algorithms (Doubly Linked List, Stack, Queue, Separate Chaining Hash Table, Binary Search Tree, Merge Sort, "
            "Quick Sort, Linear Search, Binary Search) to a persistent JSON-file storage layer and an SQL query engine."
        )
        ctk.CTkLabel(card1, text=desc_text, font=(FONT_FAMILY, 10), text_color=COLOR_TEXT_SECONDARY, justify="left", wraplength=850).pack(anchor="w", padx=16, pady=(0, 14))

        # -------------------------------------------------------------
        # 2. Team Division (3 Members)
        # -------------------------------------------------------------
        card2 = ctk.CTkFrame(scroll, fg_color=COLOR_CARD_DARK, corner_radius=10)
        card2.pack(fill="x", pady=6)

        ctk.CTkLabel(card2, text="👥 3-Member Independent Team Division", font=(FONT_FAMILY, 13, "bold"), text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(12, 6))

        team_grid = ctk.CTkFrame(card2, fg_color="transparent")
        team_grid.pack(fill="x", padx=16, pady=(0, 14))
        team_grid.grid_columnconfigure((0, 1, 2), weight=1)

        # Member 1
        m1 = ctk.CTkFrame(team_grid, fg_color="#202327", corner_radius=8)
        m1.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=4)
        ctk.CTkLabel(m1, text="Member 1 — Core & Storage", font=(FONT_FAMILY, 11, "bold"), text_color="#A6E22E").pack(anchor="w", padx=12, pady=(10, 2))
        m1_items = "• Database & Table Models\n• Record CRUD Operations\n• Schema & Type Validation\n• Atomic JSON Persistence\n• Doubly Linked List (Rows)\n• Stack (Query History)\n• Queue (Operation Log)"
        ctk.CTkLabel(m1, text=m1_items, font=(FONT_FAMILY, 9), text_color=COLOR_TEXT_SECONDARY, justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        # Member 2
        m2 = ctk.CTkFrame(team_grid, fg_color="#202327", corner_radius=8)
        m2.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)
        ctk.CTkLabel(m2, text="Member 2 — DSA & Engine", font=(FONT_FAMILY, 11, "bold"), text_color="#A78BFA").pack(anchor="w", padx=12, pady=(10, 2))
        m2_items = "• Separate Chaining HashTable\n• Binary Search Tree (BST)\n• Linear & Binary Search\n• Merge & Quick Sort\n• SQL Query Lexer & Parser\n• Query Execution Engine\n• Performance Benchmark"
        ctk.CTkLabel(m2, text=m2_items, font=(FONT_FAMILY, 9), text_color=COLOR_TEXT_SECONDARY, justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        # Member 3
        m3 = ctk.CTkFrame(team_grid, fg_color="#202327", corner_radius=8)
        m3.grid(row=0, column=2, sticky="nsew", padx=(6, 0), pady=4)
        ctk.CTkLabel(m3, text="Member 3 — GUI & Integration", font=(FONT_FAMILY, 11, "bold"), text_color="#6EE7B7").pack(anchor="w", padx=12, pady=(10, 2))
        m3_items = "• CustomTkinter Desktop GUI\n• Dashboard & KPI Feeds\n• Table Schema Explorer\n• SQL Query Editor Interface\n• Visual Search & Sort Panel\n• Canvas Charts\n• Pytest Suite & PyInstaller"
        ctk.CTkLabel(m3, text=m3_items, font=(FONT_FAMILY, 9), text_color=COLOR_TEXT_SECONDARY, justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        # -------------------------------------------------------------
        # 3. Viva Voce Defense Guide
        # -------------------------------------------------------------
        card3 = ctk.CTkFrame(scroll, fg_color=COLOR_CARD_DARK, corner_radius=10)
        card3.pack(fill="x", pady=6)

        ctk.CTkLabel(card3, text="💡 Viva Voce Defense Guide — Key Questions & Answers", font=(FONT_FAMILY, 13, "bold"), text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(12, 6))

        viva_qa = [
            (
                "Q1. Why did you use a Doubly Linked List for table record storage?",
                "Answer: A Doubly Linked List enables O(1) row insertion (appending/prepending) and O(1) unlinking when a node reference is known during deletion. It models dynamically allocated database memory without reserving large contiguous blocks of fixed memory."
            ),
            (
                "Q2. Why does your Hash Table use Separate Chaining instead of Open Addressing?",
                "Answer: In database indexing, non-unique secondary columns often contain duplicate values or hash collisions. Separate Chaining resolves collisions cleanly by maintaining linked list chains per bucket and allows dynamic resizing without clustering penalties."
            ),
            (
                "Q3. How do you implement the Stack and Queue, and where are they used in MiniDB?",
                "Answer: Both are implemented using custom linked nodes. The Stack (LIFO) maintains the SQL query history, enabling users to recall and re-run past queries. The Queue (FIFO) logs transactional database operations in chronological order for audit and dashboard feeds."
            ),
            (
                "Q4. Why implement both Hash Index and BST Index?",
                "Answer: Hash Indexes provide instant O(1) lookups for equality checks (e.g., WHERE student_id = 101), but cannot evaluate inequalities or range queries. Binary Search Trees (BST) keep keys in sorted order, making them ideal for range searches (e.g., WHERE gpa BETWEEN 3.5 AND 4.0) and ordered scans in O(log N) time."
            ),
            (
                "Q5. Why did you implement Merge Sort for table ordering?",
                "Answer: Merge Sort is a stable divide-and-conquer algorithm with guaranteed O(N log N) worst-case time complexity. Stability is critical in databases to preserve the existing relative order of rows with identical sort keys."
            ),
            (
                "Q6. How does Binary Search work and what is its prerequisite?",
                "Answer: Binary Search operates in O(log N) by repeatedly halving the search space. Its prerequisite is that data must be pre-sorted by the search key. In MiniDB, we sort rows using Merge Sort before running Binary Search."
            ),
            (
                "Q7. How is data persisted and protected against corruption?",
                "Answer: Databases and tables persist as JSON files in data/databases/<DBName>/<Table>.json. File writes are atomic: changes are written to a temporary file (.tmp) first and then atomically replaced, preventing corrupted files if the app closes mid-save."
            ),
        ]

        for q, a in viva_qa:
            q_box = ctk.CTkFrame(card3, fg_color="#202327", corner_radius=6)
            q_box.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(q_box, text=q, font=(FONT_FAMILY, 10, "bold"), text_color="#A6E22E").pack(anchor="w", padx=12, pady=(8, 2))
            ctk.CTkLabel(q_box, text=a, font=(FONT_FAMILY, 9), text_color=COLOR_TEXT_SECONDARY, justify="left", wraplength=850).pack(anchor="w", padx=12, pady=(0, 8))
