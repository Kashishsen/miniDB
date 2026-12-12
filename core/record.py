"""
MiniDB - Core Domain Layer
Module: record.py
Description: Data record (row) representation for tables in MiniDB.
Educational Purpose: Encapsulates row data, providing clean accessor methods,
immutability helpers, and dictionary serialization.
"""

from typing import Any, Dict, Optional
import uuid


class Record:
    """Represents a single row of data inside a table."""

    def __init__(self, values: Dict[str, Any], row_id: Optional[str] = None):
        # Unique identifier for the record instance within memory
        self.row_id: str = row_id or str(uuid.uuid4())[:8]
        # Stores column name -> validated value mapping
        self._values: Dict[str, Any] = dict(values)

    def get(self, column_name: str, default: Any = None) -> Any:
        """Retrieves value for the specified column."""
        return self._values.get(column_name, default)

    def set(self, column_name: str, value: Any) -> None:
        """Sets or updates the value for a column."""
        self._values[column_name] = value

    def has_column(self, column_name: str) -> bool:
        """Checks if the record contains the specified column."""
        return column_name in self._values

    def to_dict(self) -> Dict[str, Any]:
        """Returns row data as a plain dictionary."""
        return dict(self._values)

    @classmethod
    def from_dict(cls, data: Dict[str, Any], row_id: Optional[str] = None) -> "Record":
        return cls(values=data, row_id=row_id)

    def __getitem__(self, column_name: str) -> Any:
        return self.get(column_name)

    def __setitem__(self, column_name: str, value: Any) -> None:
        self.set(column_name, value)

    def __contains__(self, column_name: str) -> bool:
        return self.has_column(column_name)

    def __repr__(self) -> str:
        return f"Record(id={self.row_id}, data={self._values})"
