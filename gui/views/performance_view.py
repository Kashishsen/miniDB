"""
MiniDB - GUI Views
Module: performance_view.py
Description: Performance Analyzer comparing Linear Search, Binary Search,
Hash Table Search, and BST Search across 100, 1K, 10K, and 50K records with
tabular metrics and custom Canvas graphical bar charts.
"""

import threading
import tkinter as tk
import customtkinter as ctk
from typing import Callable, Dict, List, Optional
from app.controller import AppController
from app.constants import (
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_ACCENT,
    COLOR_CYAN,
    COLOR_SUCCESS,
    COLOR_WARNING,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
    FONT_CODE,
)
from utils.performance import PerformanceBenchmark, BenchmarkResult


class PerformanceView(ctk.CTkFrame):
    """Performance comparison benchmark runner and graphical visualizer."""

    def __init__(self, master, controller: AppController, nav_callback: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.navigate = nav_callback

        self.benchmark_data: Dict[int, List[BenchmarkResult]] = {}
        self.is_running: bool = False

        self._build_ui()
        # Run default baseline benchmark for 100 & 1,000 records
        self._start_benchmark([100, 1000])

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
            text="⚡ Performance Analyzer & Benchmark",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="Empirically verifies O(1), O(log N), and O(N) execution times across scaling datasets.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        ).pack(anchor="w")

        # Action Buttons
        btn_box = ctk.CTkFrame(header, fg_color="transparent")
        btn_box.pack(side="right", padx=20, pady=14)

        self.run_100_btn = ctk.CTkButton(
            btn_box,
            text="Test 100",
            font=(FONT_FAMILY, 10),
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=75,
            height=30,
            command=lambda: self._start_benchmark([100]),
        )
        self.run_100_btn.pack(side="left", padx=3)

        self.run_1k_btn = ctk.CTkButton(
            btn_box,
            text="Test 1,000",
            font=(FONT_FAMILY, 10),
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=85,
            height=30,
            command=lambda: self._start_benchmark([1000]),
        )
        self.run_1k_btn.pack(side="left", padx=3)

        self.run_10k_btn = ctk.CTkButton(
            btn_box,
            text="Test 10,000",
            font=(FONT_FAMILY, 10),
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=90,
            height=30,
            command=lambda: self._start_benchmark([10000]),
        )
        self.run_10k_btn.pack(side="left", padx=3)

        self.run_50k_btn = ctk.CTkButton(
            btn_box,
            text="Test 50,000",
            font=(FONT_FAMILY, 10),
            fg_color="#3A4047",
            hover_color="#3A4047",
            width=90,
            height=30,
            command=lambda: self._start_benchmark([50000]),
        )
        self.run_50k_btn.pack(side="left", padx=3)

        self.run_all_btn = ctk.CTkButton(
            btn_box,
            text="▶ Run Full Suite",
            font=(FONT_FAMILY, 10, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=120,
            height=30,
            command=lambda: self._start_benchmark([100, 1000, 10000, 50000]),
        )
        self.run_all_btn.pack(side="left", padx=(6, 0))

        # -------------------------------------------------------------
        # 2. Status & Progress Banner
        # -------------------------------------------------------------
        self.status_frame = ctk.CTkFrame(self, fg_color=COLOR_CARD_DARK, corner_radius=8, height=36)
        self.status_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        self.status_frame.grid_propagate(False)

        self.progress_bar = ctk.CTkProgressBar(self.status_frame, width=200, height=8, progress_color=COLOR_PRIMARY)
        self.progress_bar.pack(side="left", padx=16, pady=14)
        self.progress_bar.set(0.0)

        self.status_lbl = ctk.CTkLabel(
            self.status_frame,
            text="Ready. Select dataset size to benchmark.",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.status_lbl.pack(side="left", padx=8)

        # -------------------------------------------------------------
        # 3. Main Split View: Comparison Table & Graphical Canvas Chart
        # -------------------------------------------------------------
        split_row = ctk.CTkFrame(self, fg_color="transparent")
        split_row.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 16))
        split_row.grid_rowconfigure(0, weight=1)
        split_row.grid_columnconfigure(0, weight=5)
        split_row.grid_columnconfigure(1, weight=5)

        # Left Panel: Data Table
        left_panel = ctk.CTkFrame(split_row, fg_color=COLOR_CARD_DARK, corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            left_panel,
            text="📊 Benchmark Results Matrix (Execution Time & Comparisons)",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 6))

        self.table_scroll = ctk.CTkScrollableFrame(left_panel, fg_color="#202327", corner_radius=8)
        self.table_scroll.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 14))

        # Right Panel: Graphical Canvas Chart
        right_panel = ctk.CTkFrame(split_row, fg_color=COLOR_CARD_DARK, corner_radius=10)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        chart_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        chart_header.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 6))

        ctk.CTkLabel(
            chart_header,
            text="📈 Execution Time Comparison Chart",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(side="left")

        # Canvas for drawing bar chart
        self.chart_canvas = tk.Canvas(
            right_panel,
            bg="#202327",
            highlightthickness=1,
            highlightbackground="#3A4047",
        )
        self.chart_canvas.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 14))
        self.chart_canvas.bind("<Configure>", lambda e: self._draw_chart())

    def _start_benchmark(self, sizes: List[int]):
        """Runs the benchmark asynchronously in a background thread."""
        if self.is_running:
            return

        self.is_running = True
        self.progress_bar.set(0.2)
        self.status_lbl.configure(text=f"Benchmarking datasets {sizes}... Please wait.")

        def _worker():
            for idx, size in enumerate(sizes):
                results = PerformanceBenchmark.run_benchmark_for_size(size)
                self.benchmark_data[size] = results
                prog = (idx + 1) / len(sizes)
                self.after(0, lambda p=prog, s=size: self._update_progress(p, s))

            self.after(0, self._on_benchmark_complete)

        thread = threading.Thread(target=_worker, daemon=True)
        thread.start()

    def _update_progress(self, progress: float, current_size: int):
        self.progress_bar.set(progress)
        self.status_lbl.configure(text=f"Completed size N = {current_size:,} records...")
        self._render_matrix()
        self._draw_chart()

    def _on_benchmark_complete(self):
        self.is_running = False
        self.progress_bar.set(1.0)
        self.status_lbl.configure(text="Benchmark complete! Data table and chart updated.")
        self._render_matrix()
        self._draw_chart()

    def _render_matrix(self):
        """Renders comparative cards inside table scroll."""
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not self.benchmark_data:
            return

        # Header card
        hdr = ctk.CTkFrame(self.table_scroll, fg_color="#262A2F", corner_radius=6)
        hdr.pack(fill="x", pady=2)
        hdr.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(hdr, text="Algorithm", font=(FONT_FAMILY, 10, "bold"), text_color="#A6E22E").grid(row=0, column=0, padx=8, pady=6, sticky="w")
        ctk.CTkLabel(hdr, text="Complexity", font=(FONT_FAMILY, 10, "bold"), text_color="#A6E22E").grid(row=0, column=1, padx=8, pady=6)
        ctk.CTkLabel(hdr, text="Time (µs)", font=(FONT_FAMILY, 10, "bold"), text_color="#A6E22E").grid(row=0, column=2, padx=8, pady=6)
        ctk.CTkLabel(hdr, text="Comparisons", font=(FONT_FAMILY, 10, "bold"), text_color="#A6E22E").grid(row=0, column=3, padx=8, pady=6)

        # For each size tested
        for size in sorted(self.benchmark_data.keys()):
            size_hdr = ctk.CTkFrame(self.table_scroll, fg_color="#1D2024", corner_radius=4)
            size_hdr.pack(fill="x", pady=(8, 2))
            ctk.CTkLabel(
                size_hdr,
                text=f"📁 Dataset Size: {size:,} Records",
                font=(FONT_FAMILY, 10, "bold"),
                text_color=COLOR_SUCCESS,
            ).pack(anchor="w", padx=10, pady=4)

            results = self.benchmark_data[size]
            for r in results:
                row_card = ctk.CTkFrame(self.table_scroll, fg_color="#262A2F", corner_radius=4)
                row_card.pack(fill="x", pady=1)
                row_card.grid_columnconfigure((0, 1, 2, 3), weight=1)

                ctk.CTkLabel(row_card, text=r.algorithm, font=(FONT_FAMILY, 10, "bold"), text_color=COLOR_TEXT_PRIMARY).grid(row=0, column=0, padx=8, pady=4, sticky="w")
                ctk.CTkLabel(row_card, text=r.complexity, font=(FONT_CODE, 10), text_color=COLOR_TEXT_SECONDARY).grid(row=0, column=1, padx=8, pady=4)

                time_str = f"{r.time_us:.2f} µs" if r.time_us < 1000 else f"{r.time_ms:.3f} ms"
                ctk.CTkLabel(row_card, text=time_str, font=(FONT_CODE, 10, "bold"), text_color="#FDE047").grid(row=0, column=2, padx=8, pady=4)
                ctk.CTkLabel(row_card, text=f"{r.comparisons:,}", font=(FONT_CODE, 10), text_color="#67E8F9").grid(row=0, column=3, padx=8, pady=4)

    def _draw_chart(self):
        """Draws the bar chart on Tkinter Canvas."""
        self.chart_canvas.delete("all")
        w = self.chart_canvas.winfo_width()
        h = self.chart_canvas.winfo_height()

        if w < 100 or h < 100 or not self.benchmark_data:
            return

        # Use largest available dataset for graphical visual comparison
        max_size = max(self.benchmark_data.keys())
        results = self.benchmark_data[max_size]

        margin_left = 60
        margin_bottom = 50
        margin_top = 40
        margin_right = 30

        chart_w = w - margin_left - margin_right
        chart_h = h - margin_top - margin_bottom

        # Chart Title on Canvas
        self.chart_canvas.create_text(
            w // 2, 20,
            text=f"Search Execution Time in Nanoseconds (N = {max_size:,})",
            fill="#F1F3F4",
            font=(FONT_FAMILY, 11, "bold"),
        )

        # Find max timing value for scaling
        max_time = max(max(r.execution_time_ns for r in results), 1000)

        # Draw Y-axis gridlines
        grid_steps = 4
        for i in range(grid_steps + 1):
            y = margin_top + chart_h - (i / grid_steps) * chart_h
            val = (i / grid_steps) * max_time
            val_str = f"{int(val):,} ns"
            self.chart_canvas.create_line(margin_left, y, w - margin_right, y, fill="#262A2F", dash=(2, 4))
            self.chart_canvas.create_text(margin_left - 8, y, text=val_str, fill="#C0C5CA", font=(FONT_CODE, 8), anchor="e")

        # Color mapping for each algorithm
        colors = {
            "Linear Search": COLOR_PRIMARY,
            "Binary Search": COLOR_CYAN,
            "Hash Table Search": COLOR_ACCENT,
            "BST Search": COLOR_SUCCESS,
        }

        # Draw bars
        bar_count = len(results)
        bar_width = min(60, chart_w // (bar_count * 2))
        gap = chart_w // bar_count

        for idx, r in enumerate(results):
            x_center = margin_left + idx * gap + gap // 2
            x0 = x_center - bar_width // 2
            x1 = x_center + bar_width // 2

            bar_ratio = r.execution_time_ns / max_time
            bar_height = max(4, bar_ratio * chart_h)
            y1 = margin_top + chart_h
            y0 = y1 - bar_height

            color = colors.get(r.algorithm, "#A6E22E")

            # Draw bar rectangle
            self.chart_canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#3A4047")

            # Timing label above bar
            time_label = f"{r.execution_time_ns:,} ns"
            self.chart_canvas.create_text(x_center, y0 - 8, text=time_label, fill="#F1F3F4", font=(FONT_CODE, 8, "bold"))

            # Algorithm label below X axis
            short_name = r.algorithm.replace(" Search", "").replace(" Table", "")
            self.chart_canvas.create_text(x_center, y1 + 14, text=short_name, fill="#C0C5CA", font=(FONT_FAMILY, 9, "bold"))
            self.chart_canvas.create_text(x_center, y1 + 28, text=r.complexity, fill="#858D95", font=(FONT_CODE, 8))
