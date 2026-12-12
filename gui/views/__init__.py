"""
MiniDB - GUI Views Package
Exports:
- DashboardView
- DatabaseView
- TableView
- QueryEditorView
- SearchView
- IndexView
- PerformanceView
- SettingsView
- AboutView
"""

from gui.views.dashboard_view import DashboardView
from gui.views.database_view import DatabaseView
from gui.views.table_view import TableView
from gui.views.query_editor_view import QueryEditorView
from gui.views.search_view import SearchView
from gui.views.index_view import IndexView
from gui.views.performance_view import PerformanceView
from gui.views.settings_view import SettingsView
from gui.views.about_view import AboutView

__all__ = [
    "DashboardView",
    "DatabaseView",
    "TableView",
    "QueryEditorView",
    "SearchView",
    "IndexView",
    "PerformanceView",
    "SettingsView",
    "AboutView",
]
