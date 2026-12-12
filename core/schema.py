"""
MiniDB - Core Domain Layer
Module: schema.py
Description: Table schema management and validation rules.
Educational Purpose: Enforces database integrity, column constraints,
type checking, and primary key definition.
"""

from typing import Any, Dict, List, Optional
from core.column import Column, DataType


class Schema:
    """Manages table column definitions, constraints, and validation."""

    def __init__(self, columns: List[Column]):
        if not columns:
            raise ValueError("Schema must contain at least one column")

        self.columns: List[Column] = list(columns)
        self._column_map: Dict[str, Column] = {}
        self.primary_key: Optional[str] = None

        # Build lookup map and validate primary keys
        pk_count = 0
        for col in self.columns:
            lower_name = col.name.lower()
            if lower_name in self._column_map:
                raise ValueError(f"Duplicate column name '{col.name}' in schema")
            self._column_map[lower_name] = col

            if col.is_primary_key:
                pk_count += 1
                self.primary_key = col.name

        if pk_count > 1:
            raise ValueError("Composite primary keys are not supported; only one primary key allowed")

    def get_column(self, name: str) -> Optional[Column]:
        """Looks up a column by name (case-insensitive)."""
        return self._column_map.get(name.lower())

    def has_column(self, name: str) -> bool:
        """Checks if column exists."""
        return name.lower() in self._column_map

    def column_names(self) -> List[str]:
        """Returns list of original column names in declared order."""
        return [col.name for col in self.columns]

    def validate_record(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates and casts raw record dictionary against column schemas.
        Ensures all non-nullable fields are present and types match.
        Returns a clean dictionary of validated values.
        """
        clean_record: Dict[str, Any] = {}

        # Case-insensitive map of input data
        input_map = {k.lower(): v for k, v in raw_data.items()}

        for col in self.columns:
            col_lower = col.name.lower()
            raw_val = input_map.get(col_lower, None)

            # Cast and validate against column rule
            cast_val = col.validate_and_cast(raw_val)
            clean_record[col.name] = cast_val

        return clean_record

    def to_dict(self) -> List[Dict[str, Any]]:
        """Serializes schema definition to a list of column dicts."""
        return [col.to_dict() for col in self.columns]

    @classmethod
    def from_dict(cls, data: List[Dict[str, Any]]) -> "Schema":
        """Reconstructs schema from serialized list of column dicts."""
        columns = [Column.from_dict(c) for c in data]
        return cls(columns)

    def __repr__(self) -> str:
        cols_str = ", ".join(f"{c.name}: {c.data_type}" for c in self.columns)
        return f"Schema({cols_str})"
