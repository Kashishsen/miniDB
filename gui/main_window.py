"""MiniDB main desktop window with a minimal charcoal and lime interface."""

import customtkinter as ctk
from typing import Dict

from app.controller import AppController
from app.constants import (
    APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT,
    COLOR_BG_DARK, COLOR_PRIMARY, COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, FONT_FAMILY,
)
from gui.views import (
    DatabaseView, TableView, QueryEditorView,
    SearchView, IndexView, PerformanceView,
)


class MainWindow(ctk.CTk):
    """Main application window and navigation container."""

    def __init__(self, controller: AppController):
        super().__init__()
        self.controller = controller

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.configure(fg_color=COLOR_BG_DARK)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        self.views: Dict[str, ctk.CTkFrame] = {}
        self.nav_buttons: Dict[str, ctk.CTkButton] = {}
        self.current_view_name = "Databases"

        self._build_layout()
        self._init_views()
        self.navigate("Databases")
        self.controller.register_listener(self._handle_controller_event)

    def _build_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.sidebar = ctk.CTkFrame(
            self, fg_color="#1D2024", corner_radius=0, width=220
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(2, weight=1)

        # Simple brand: no subtitle, status panel or engine description.
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(28, 30))

        ctk.CTkLabel(
            brand, text="▤  MiniDB",
            font=(FONT_FAMILY, 23, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        ).pack(anchor="w")

        separator = ctk.CTkFrame(self.sidebar, height=1, fg_color="#383D43")
        separator.pack(fill="x", padx=18, pady=(0, 18))

        nav_items = [
            ("Databases", "▤   Databases"),
            ("Tables", "▦   Tables"),
            ("Query Editor", "</>   SQL Editor"),
            ("Indexes", "▧   Indexes"),
            ("Search", "⌕   Search"),
            ("Performance", "▥   Performance"),
        ]

        nav_area = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_area.pack(fill="x", padx=12)

        for key, label in nav_items:
            button = ctk.CTkButton(
                nav_area,
                text=label,
                font=(FONT_FAMILY, 13, "bold"),
                fg_color="transparent",
                text_color=COLOR_TEXT_SECONDARY,
                hover_color="#30363C",
                anchor="w",
                height=42,
                corner_radius=7,
                command=lambda name=key: self.navigate(name),
            )
            button.pack(fill="x", pady=4)
            self.nav_buttons[key] = button

        self.content_frame = ctk.CTkFrame(self, fg_color=COLOR_BG_DARK, corner_radius=0)
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

    def _init_views(self):
        self.views["Databases"] = DatabaseView(
            self.content_frame, self.controller, self.navigate
        )
        self.views["Tables"] = TableView(
            self.content_frame, self.controller, self.navigate
        )
        self.views["Query Editor"] = QueryEditorView(
            self.content_frame, self.controller, self.navigate
        )
        self.views["Indexes"] = IndexView(
            self.content_frame, self.controller, self.navigate
        )
        self.views["Search"] = SearchView(
            self.content_frame, self.controller, self.navigate
        )
        self.views["Performance"] = PerformanceView(
            self.content_frame, self.controller, self.navigate
        )

        for view in self.views.values():
            view.grid(row=0, column=0, sticky="nsew")

    def navigate(self, view_name: str):
        if view_name not in self.views:
            return

        self.current_view_name = view_name
        target = self.views[view_name]
        target.tkraise()

        if hasattr(target, "refresh"):
            target.refresh()

        for key, button in self.nav_buttons.items():
            active = key == view_name
            button.configure(
                fg_color="#A6E22E" if active else "transparent",
                text_color="#17191C" if active else COLOR_TEXT_SECONDARY,
                hover_color=COLOR_PRIMARY_HOVER if active else "#30363C",
            )

    def _handle_controller_event(self, event_name: str, payload):
        current_view = self.views.get(self.current_view_name)
        if current_view and hasattr(current_view, "refresh"):
            current_view.refresh()

        if event_name == "LOAD_SQL" and "Query Editor" in self.views:
            self.views["Query Editor"].set_sql_text(str(payload))
