"""
MiniDB - Core Domain Layer
Module: database.py
Description: Database domain model managing a collection of tables and metadata.
Educational Purpose: Encapsulates database-level operations, schema catalogs,
and statistics for the application and GUI dashboard.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from core.table import Table
from core.schema import Schema


class Database:
    """Represents a database containing multiple tables in MiniDB."""

    def __init__(self, name: str, description: str = "", created_at: Optional[str] = None):
        self.name: str = name.strip()
        self.description: str = description
        self.created_at: str = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Stores table_name.lower() -> Table instance
        self.tables: Dict[str, Table] = {}

        if not self.name:
            raise ValueError("Database name cannot be empty")

    def create_table(self, name: str, schema: Schema) -> Table:
        """Creates a new table and adds it to the database."""
        table_key = name.strip().lower()
        if table_key in self.tables:
            raise ValueError(f"Table '{name}' already exists in database '{self.name}'")

        table = Table(name=name, schema=schema)
        self.tables[table_key] = table
        return table

    def get_table(self, name: str) -> Optional[Table]:
        """Retrieves a table by name (case-insensitive)."""
        return self.tables.get(name.strip().lower())

    def has_table(self, name: str) -> bool:
        """Checks if a table exists."""
        return name.strip().lower() in self.tables

    def drop_table(self, name: str) -> bool:
        """Drops a table from the database."""
        table_key = name.strip().lower()
        if table_key in self.tables:
            del self.tables[table_key]
            return True
        return False

    def list_tables(self) -> List[str]:
        """Returns names of all tables."""
        return [t.name for t in self.tables.values()]

    def total_records(self) -> int:
        """Returns total number of records across all tables."""
        return sum(len(t) for t in self.tables.values())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes database metadata (without table contents)."""
        return {
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "tables": self.list_tables(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Database":
        """Instantiates Database from metadata dictionary."""
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            created_at=data.get("created_at"),
        )

    def __repr__(self) -> str:
        return f"Database('{self.name}', tables={len(self.tables)}, total_records={self.total_records()})"
