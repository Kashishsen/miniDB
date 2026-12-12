"""
MiniDB - Query Engine
Module: validator.py
Description: Semantic validation of parsed queries against active database schemas.
Educational Purpose: Distinguishes between syntax errors (caught by parser)
and semantic errors (missing tables, unknown columns, type mismatches).
"""

from typing import Optional
from core.database import Database
from core.table import Table
from engine.query_parser import ParsedQuery, QueryType


class QueryValidator:
    """Validates semantic correctness of parsed SQL queries."""

    @classmethod
    def validate(cls, parsed: ParsedQuery, active_db: Optional[Database]) -> None:
        """
        Validates query against active database.
        Raises ValueError with descriptive user-friendly message on failure.
        """
        if active_db is None:
            raise ValueError("No active database selected. Please open or create a database first.")

        # 1. CREATE TABLE
        if parsed.query_type == QueryType.CREATE_TABLE:
            if active_db.has_table(parsed.table_name):
                raise ValueError(
                    f"Table '{parsed.table_name}' already exists in database '{active_db.name}'"
                )
            if not parsed.columns:
                raise ValueError("CREATE TABLE must define at least one column")
            return

        # For all other commands, verify table exists
        table: Optional[Table] = active_db.get_table(parsed.table_name)
        if table is None:
            raise ValueError(
                f"Table '{parsed.table_name}' does not exist in database '{active_db.name}'"
            )

        # 2. DROP TABLE
        if parsed.query_type == QueryType.DROP_TABLE:
            return

        # 3. INSERT INTO
        if parsed.query_type == QueryType.INSERT:
            schema_cols = table.schema.column_names()
            if parsed.columns:
                # User specified column list: INSERT INTO table (a, b) VALUES (1, 2)
                for col in parsed.columns:
                    if not table.schema.has_column(col):
                        raise ValueError(f"Unknown column '{col}' in table '{table.name}'")
                if len(parsed.columns) != len(parsed.values):
                    raise ValueError(
                        f"Column count ({len(parsed.columns)}) doesn't match value count ({len(parsed.values)})"
                    )
            else:
                # INSERT INTO table VALUES (1, 2, 3...)
                if len(parsed.values) != len(schema_cols):
                    raise ValueError(
                        f"Expected {len(schema_cols)} values matching table columns {schema_cols}, got {len(parsed.values)}"
                    )

        # 4. SELECT
        elif parsed.query_type == QueryType.SELECT:
            if parsed.columns != ["*"]:
                for col in parsed.columns:
                    if not table.schema.has_column(col):
                        raise ValueError(f"Unknown column '{col}' in SELECT clause for table '{table.name}'")

            if parsed.order_by_col:
                if not table.schema.has_column(parsed.order_by_col):
                    raise ValueError(
                        f"Unknown column '{parsed.order_by_col}' in ORDER BY clause for table '{table.name}'"
                    )

            if parsed.where_condition:
                cls._validate_where_columns(parsed.where_condition, table)

        # 5. UPDATE
        elif parsed.query_type == QueryType.UPDATE:
            for col in parsed.update_assignments.keys():
                if not table.schema.has_column(col):
                    raise ValueError(f"Unknown column '{col}' in UPDATE SET clause for table '{table.name}'")

            if parsed.where_condition:
                cls._validate_where_columns(parsed.where_condition, table)

        # 6. DELETE
        elif parsed.query_type == QueryType.DELETE:
            if parsed.where_condition:
                cls._validate_where_columns(parsed.where_condition, table)

        # 7. CREATE INDEX
        elif parsed.query_type == QueryType.CREATE_INDEX:
            col_name = parsed.columns[0]
            if not table.schema.has_column(col_name):
                raise ValueError(f"Cannot create index: Column '{col_name}' does not exist in table '{table.name}'")

        # 8. DROP INDEX
        elif parsed.query_type == QueryType.DROP_INDEX:
            col_name = parsed.columns[0]
            if not table.index_manager.has_index(col_name):
                raise ValueError(f"No index exists on column '{col_name}' in table '{table.name}'")

    @classmethod
    def _validate_where_columns(cls, where_condition, table: Table) -> None:
        """Helper to ensure all columns referenced in WHERE conditions exist in schema."""
        for cond in where_condition.conditions:
            if not table.schema.has_column(cond.column):
                raise ValueError(f"Unknown column '{cond.column}' in WHERE clause for table '{table.name}'")
