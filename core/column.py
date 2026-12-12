"""
MiniDB - Core Domain Layer
Module: column.py
Description: Table column definition, data types, and constraint validation.
Educational Purpose: Demonstrates schema type safety (INT, FLOAT, STRING, BOOLEAN),
nullability constraints, and primary key enforcement in a custom DBMS.
"""

from typing import Any, Optional, Dict


class DataType:
    """Supported data types in MiniDB."""
    INT = "INT"
    FLOAT = "FLOAT"
    STRING = "STRING"
    BOOLEAN = "BOOLEAN"

    ALL_TYPES = [INT, FLOAT, STRING, BOOLEAN]

    @classmethod
    def is_valid(cls, type_str: str) -> bool:
        return type_str.upper() in cls.ALL_TYPES

    @classmethod
    def normalize(cls, type_str: str) -> str:
        upper = type_str.upper()
        if upper in ("INTEGER", "INT"):
            return cls.INT
        if upper in ("REAL", "DOUBLE", "FLOAT"):
            return cls.FLOAT
        if upper in ("TEXT", "VARCHAR", "CHAR", "STRING"):
            return cls.STRING
        if upper in ("BOOL", "BOOLEAN"):
            return cls.BOOLEAN
        raise ValueError(f"Unsupported data type '{type_str}'. Allowed: {cls.ALL_TYPES}")


class Column:
    """Defines a table column's schema and constraints."""

    def __init__(
        self,
        name: str,
        data_type: str,
        is_primary_key: bool = False,
        is_nullable: bool = True,
        default_value: Any = None,
    ):
        self.name: str = name.strip()
        self.data_type: str = DataType.normalize(data_type)
        self.is_primary_key: bool = is_primary_key
        # Primary keys can never be nullable
        self.is_nullable: bool = False if is_primary_key else is_nullable
        self.default_value: Any = default_value

        if not self.name:
            raise ValueError("Column name cannot be empty")

    def validate_and_cast(self, value: Any) -> Any:
        """
        Validates the incoming value against the column's type and nullability constraints.
        Returns the casted/normalized value.
        """
        # Handle None or empty string for nullable fields
        if value is None or (isinstance(value, str) and value.strip() == "" and self.data_type != DataType.STRING):
            if not self.is_nullable:
                if self.default_value is not None:
                    return self.default_value
                raise ValueError(f"Column '{self.name}' cannot be NULL")
            return None

        # Type casting and verification
        try:
            if self.data_type == DataType.INT:
                if isinstance(value, bool):
                    raise ValueError("Boolean value not acceptable for INT")
                return int(value)

            elif self.data_type == DataType.FLOAT:
                if isinstance(value, bool):
                    raise ValueError("Boolean value not acceptable for FLOAT")
                return float(value)

            elif self.data_type == DataType.STRING:
                return str(value)

            elif self.data_type == DataType.BOOLEAN:
                if isinstance(value, bool):
                    return value
                if isinstance(value, (int, float)):
                    return bool(value)
                s = str(value).strip().lower()
                if s in ("true", "t", "yes", "1"):
                    return True
                if s in ("false", "f", "no", "0"):
                    return False
                raise ValueError(f"Cannot cast '{value}' to BOOLEAN")

        except (ValueError, TypeError) as e:
            raise ValueError(
                f"Type error for column '{self.name}': expected {self.data_type}, got '{value}' ({type(value).__name__})"
            ) from e

        return value

    def to_dict(self) -> Dict[str, Any]:
        """Serializes column definition to a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "data_type": self.data_type,
            "is_primary_key": self.is_primary_key,
            "is_nullable": self.is_nullable,
            "default_value": self.default_value,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Column":
        """Instantiates a Column from a dictionary representation."""
        return cls(
            name=data["name"],
            data_type=data["data_type"],
            is_primary_key=data.get("is_primary_key", False),
            is_nullable=data.get("is_nullable", True),
            default_value=data.get("default_value"),
        )

    def __repr__(self) -> str:
        pk_str = " PRIMARY KEY" if self.is_primary_key else ""
        null_str = " NULL" if self.is_nullable else " NOT NULL"
        return f"Column({self.name} {self.data_type}{pk_str}{null_str})"
