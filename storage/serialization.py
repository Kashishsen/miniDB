"""
MiniDB - Storage Layer
Module: serialization.py
Description: JSON serialization and deserialization helpers for MiniDB entities.
Educational Purpose: Demonstrates data marshalling between object memory structures
and persistent text-based JSON documents.
"""

from typing import Any, Dict
from core.database import Database
from core.table import Table
from core.schema import Schema


class Serialization:
    """Provides transformation between domain models and JSON dictionaries."""

    @staticmethod
    def serialize_database_meta(database: Database) -> Dict[str, Any]:
        """Serializes top-level database metadata."""
        return database.to_dict()

    @staticmethod
    def deserialize_database_meta(data: Dict[str, Any]) -> Database:
        """Restores Database instance from metadata."""
        return Database.from_dict(data)

    @staticmethod
    def serialize_table(table: Table) -> Dict[str, Any]:
        """Serializes a table's schema, records, and indexes."""
        return table.to_dict()

    @staticmethod
    def deserialize_table(data: Dict[str, Any]) -> Table:
        """Restores Table instance from full serialized table dictionary."""
        return Table.from_dict(data)
