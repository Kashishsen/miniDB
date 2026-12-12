"""
MiniDB - GUI Dialogs Package
Exports:
- ConfirmDialog
- CreateDatabaseDialog
- CreateTableDialog
- RecordDialog
"""

from gui.dialogs.confirm_dialog import ConfirmDialog
from gui.dialogs.create_database_dialog import CreateDatabaseDialog
from gui.dialogs.create_table_dialog import CreateTableDialog
from gui.dialogs.record_dialog import RecordDialog

__all__ = [
    "ConfirmDialog",
    "CreateDatabaseDialog",
    "CreateTableDialog",
    "RecordDialog",
]
