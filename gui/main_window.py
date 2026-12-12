"""
MiniDB - Main Desktop GUI Window
Module: main_window.py
Description: Central application window featuring a responsive sidebar navigation,
modern dark navy theme, and unified view routing.
"""

import customtkinter as ctk
from typing import Dict
from app.controller import AppController
from app.constants import (
    APP_NAME,
    APP_SUBTITLE,
    APP_VERSION,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    COLOR_BG_DARK,
    COLOR_SURFACE_DARK,
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    FONT_FAMILY,
)
from gui.views import (
    DashboardView,
    DatabaseView,
    TableView,
    QueryEditorView,
    SearchView,
    IndexView,
    PerformanceView,
    SettingsView,
    AboutView,
)


class MainWindow(ctk.CTk):
    """Main desktop application window container."""

    def __init__(self, controller: AppController):
        super().__init__()
        self.controller = controller

        # Window Configuration
        self.title(f"{APP_NAME} — {APP_SUBTITLE} (v{APP_VERSION})")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.configure(fg_color=COLOR_BG_DARK)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.views: Dict[str, ctk.CTkFrame] = {}
        self.nav_buttons: Dict[str, ctk.CTkButton] = {}
        self.current_view_name: str = "Dashboard"

        self._build_layout()
        self._init_views()
        self.navigate("Dashboard")

        # Subscribe to controller events
        self.controller.register_listener(self._handle_controller_event)

    def _build_layout(self):
        """Constructs sidebar grid layout."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)  # Left sidebar
        self.grid_columnconfigure(1, weight=1)  # Right content frame

        # -------------------------------------------------------------
        # Left Navigation Sidebar
        # -------------------------------------------------------------
        self.sidebar = ctk.CTkFrame(
            self,
            fg_color="#0F172A",
            corner_radius=0,
            width=230,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(10, weight=1)  # Space out footer

        # App Logo & Branding
        brand_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_box.pack(fill="x", padx=16, pady=(20, 16))

        logo_title = ctk.CTkLabel(
            brand_box,
            text=f"🗄️ {APP_NAME}",
            font=(FONT_FAMILY, 20, "bold"),
            text_color="#FFFFFF",
        )
        logo_title.pack(anchor="w")

        logo_sub = ctk.CTkLabel(
            brand_box,
            text="DSA Academic DBMS Suite",
            font=(FONT_FAMILY, 10),
            text_color=COLOR_TEXT_SECONDARY,
        )
        logo_sub.pack(anchor="w")

        # Separator line
        sep = ctk.CTkFrame(self.sidebar, fg_color="#1E293B", height=1)
        sep.pack(fill="x", padx=16, pady=(0, 12))

        # Navigation items
        nav_items = [
            ("Dashboard", "🏠  Dashboard"),
            ("Databases", "📁  Databases"),
            ("Tables", "📊  Tables"),
            ("Query Editor", "⚡  Query Editor"),
            ("Search", "🔍  Search"),
            ("Indexes", "📌  Indexes"),
            ("Performance", "📈  Performance"),
            ("Settings", "⚙️  Settings"),
            ("About", "ℹ️  About"),
        ]

        for key, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                font=(FONT_FAMILY, 11, "bold"),
                fg_color="transparent",
                text_color=COLOR_TEXT_SECONDARY,
                hover_color="#1E293B",
                anchor="w",
                height=36,
                corner_radius=6,
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = btn

        # Bottom Connection Pill
        footer = ctk.CTkFrame(self.sidebar, fg_color="#141B2D", corner_radius=8)
        footer.pack(fill="x", side="bottom", padx=12, pady=16)

        self.db_status_lbl = ctk.CTkLabel(
            footer,
            text="DB: None",
            font=(FONT_FAMILY, 10, "bold"),
            text_color="#93C5FD",
        )
        self.db_status_lbl.pack(anchor="w", padx=10, pady=(8, 2))

        engine_lbl = ctk.CTkLabel(
            footer,
            text="Engine: Custom DSA Pure Python",
            font=(FONT_FAMILY, 8),
            text_color=COLOR_TEXT_MUTED,
        )
        engine_lbl.pack(anchor="w", padx=10, pady=(0, 8))

        # -------------------------------------------------------------
        # Right Dynamic Content Frame
        # -------------------------------------------------------------
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

    def _init_views(self):
        """Instantiates all 9 views once to preserve state."""
        self.views["Dashboard"] = DashboardView(self.content_frame, self.controller, self.navigate)
        self.views["Databases"] = DatabaseView(self.content_frame, self.controller, self.navigate)
        self.views["Tables"] = TableView(self.content_frame, self.controller, self.navigate)
        self.views["Query Editor"] = QueryEditorView(self.content_frame, self.controller, self.navigate)
        self.views["Search"] = SearchView(self.content_frame, self.controller, self.navigate)
        self.views["Indexes"] = IndexView(self.content_frame, self.controller, self.navigate)
        self.views["Performance"] = PerformanceView(self.content_frame, self.controller, self.navigate)
        self.views["Settings"] = SettingsView(self.content_frame, self.controller, self.navigate)
        self.views["About"] = AboutView(self.content_frame, self.navigate)

        for view in self.views.values():
            view.grid(row=0, column=0, sticky="nsew")

    def navigate(self, view_name: str):
        """Switches active view and updates sidebar highlight."""
        if view_name not in self.views:
            return

        self.current_view_name = view_name
        target_view = self.views[view_name]
        target_view.tkraise()

        if hasattr(target_view, "refresh"):
            target_view.refresh()

        # Update button highlights
        for key, btn in self.nav_buttons.items():
            if key == view_name:
                btn.configure(
                    fg_color=COLOR_PRIMARY,
                    text_color="#FFFFFF",
                    hover_color=COLOR_PRIMARY_HOVER,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLOR_TEXT_SECONDARY,
                    hover_color="#1E293B",
                )

        self._update_db_status()

    def _update_db_status(self):
        active_db = self.controller.active_db
        if active_db:
            self.db_status_lbl.configure(text=f"DB: {active_db.name} ({len(active_db.tables)} Tbls)")
        else:
            self.db_status_lbl.configure(text="DB: None (Open DB)")

    def _handle_controller_event(self, event_name: str, payload):
        """Dispatches controller state updates to UI."""
        self._update_db_status()
        current_view = self.views.get(self.current_view_name)
        if current_view and hasattr(current_view, "refresh"):
            current_view.refresh()

        # Special event handling
        if event_name == "LOAD_SQL" and "Query Editor" in self.views:
            self.views["Query Editor"].set_sql_text(str(payload))
