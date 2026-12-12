"""
MiniDB - Query Engine
Module: query_parser.py
Description: SQL-like query parser converting raw SQL statements into structured AST objects.
Educational Purpose: Teaches lexical analysis, regex pattern matching,
and parsing rules for relational SQL commands without external SQL parser dependencies.
"""

import re
from typing import Any, Dict, List, Optional
from core.column import Column, DataType
from engine.condition import CompoundCondition


class QueryType:
    CREATE_TABLE = "CREATE_TABLE"
    INSERT = "INSERT"
    SELECT = "SELECT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    DROP_TABLE = "DROP_TABLE"
    CREATE_INDEX = "CREATE_INDEX"
    DROP_INDEX = "DROP_INDEX"


class ParsedQuery:
    """Encapsulates the structured representation of a parsed SQL query."""

    def __init__(
        self,
        query_type: str,
        table_name: str,
        raw_query: str,
        columns: Optional[List[Any]] = None,
        values: Optional[List[Any]] = None,
        update_assignments: Optional[Dict[str, Any]] = None,
        where_condition: Optional[CompoundCondition] = None,
        order_by_col: Optional[str] = None,
        order_by_dir: str = "ASC",
        index_type: Optional[str] = None,
    ):
        self.query_type: str = query_type
        self.table_name: str = table_name.strip()
        self.raw_query: str = raw_query.strip()
        self.columns: List[Any] = columns or []
        self.values: List[Any] = values or []
        self.update_assignments: Dict[str, Any] = update_assignments or {}
        self.where_condition: Optional[CompoundCondition] = where_condition
        self.order_by_col: Optional[str] = order_by_col
        self.order_by_dir: str = order_by_dir.upper()
        self.index_type: Optional[str] = index_type

    def __repr__(self) -> str:
        return f"ParsedQuery(type={self.query_type}, table={self.table_name})"


class QueryParser:
    """Parses SQL query text into ParsedQuery AST objects."""

    @classmethod
    def parse(cls, sql_text: str) -> ParsedQuery:
        """Parses a single SQL statement."""
        cleaned = cls._clean_sql(sql_text)
        if not cleaned:
            raise ValueError("Empty query string")

        upper_first = cleaned.split()[0].upper()

        if upper_first == "SELECT":
            return cls._parse_select(cleaned)
        elif upper_first == "INSERT":
            return cls._parse_insert(cleaned)
        elif upper_first == "CREATE":
            if "INDEX" in cleaned.upper():
                return cls._parse_create_index(cleaned)
            return cls._parse_create_table(cleaned)
        elif upper_first == "UPDATE":
            return cls._parse_update(cleaned)
        elif upper_first == "DELETE":
            return cls._parse_delete(cleaned)
        elif upper_first == "DROP":
            if "INDEX" in cleaned.upper():
                return cls._parse_drop_index(cleaned)
            return cls._parse_drop_table(cleaned)
        else:
            raise ValueError(
                f"Unsupported SQL command: '{upper_first}'. "
                "MiniDB supports SELECT, INSERT, UPDATE, DELETE, CREATE TABLE, DROP TABLE, CREATE INDEX, DROP INDEX."
            )

    @staticmethod
    def _clean_sql(sql: str) -> str:
        """Removes SQL comments, trailing semicolons, and trims whitespace."""
        # Strip line comments (-- comment)
        lines = [line.split("--")[0] for line in sql.splitlines()]
        cleaned = " ".join(lines).strip()
        # Remove trailing semicolon
        if cleaned.endswith(";"):
            cleaned = cleaned[:-1].strip()
        return cleaned

    @classmethod
    def _parse_select(cls, sql: str) -> ParsedQuery:
        """
        Parses:
        SELECT [cols | *] FROM <table> [WHERE <cond>] [ORDER BY <col> [ASC|DESC]]
        """
        pattern = re.compile(
            r"^SELECT\s+(.+?)\s+FROM\s+([a-zA-Z_][a-zA-Z0-9_]*)"
            r"(?:\s+WHERE\s+(.+?))?"
            r"(?:\s+ORDER\s+BY\s+([a-zA-Z_][a-zA-Z0-9_]*)(?:\s+(ASC|DESC))?)?$",
            re.IGNORECASE,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed SELECT query syntax: '{sql}'")

        cols_str, table_name, where_clause, order_by_col, order_by_dir = match.groups()

        # Parse column list
        if cols_str.strip() == "*":
            columns = ["*"]
        else:
            columns = [c.strip() for c in cols_str.split(",") if c.strip()]

        where_cond = CompoundCondition.parse(where_clause) if where_clause else None
        dir_val = order_by_dir.upper() if order_by_dir else "ASC"

        return ParsedQuery(
            query_type=QueryType.SELECT,
            table_name=table_name,
            raw_query=sql,
            columns=columns,
            where_condition=where_cond,
            order_by_col=order_by_col,
            order_by_dir=dir_val,
        )

    @classmethod
    def _parse_insert(cls, sql: str) -> ParsedQuery:
        """
        Parses:
        INSERT INTO <table> [(col1, col2, ...)] VALUES (val1, val2, ...)
        """
        pattern = re.compile(
            r"^INSERT\s+INTO\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*(?:\((.+?)\))?\s*VALUES\s*\((.+?)\)$",
            re.IGNORECASE,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed INSERT INTO query syntax: '{sql}'")

        table_name, cols_str, vals_str = match.groups()

        columns = [c.strip() for c in cols_str.split(",")] if cols_str else []
        values = cls._split_values_respecting_quotes(vals_str)

        return ParsedQuery(
            query_type=QueryType.INSERT,
            table_name=table_name,
            raw_query=sql,
            columns=columns,
            values=values,
        )

    @classmethod
    def _parse_create_table(cls, sql: str) -> ParsedQuery:
        """
        Parses:
        CREATE TABLE <table> (col1 TYPE [PRIMARY KEY], col2 TYPE [NOT NULL], ...)
        """
        pattern = re.compile(
            r"^CREATE\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.+)\)$",
            re.IGNORECASE | re.DOTALL,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed CREATE TABLE query syntax: '{sql}'")

        table_name, col_defs_str = match.groups()
        column_defs = []

        # Split column definitions by comma
        for col_def in col_defs_str.split(","):
            col_def = col_def.strip()
            if not col_def:
                continue

            parts = col_def.split()
            if len(parts) < 2:
                raise ValueError(f"Invalid column definition: '{col_def}'")

            col_name = parts[0]
            col_type = parts[1]
            is_pk = "PRIMARY KEY" in col_def.upper()
            is_nullable = "NOT NULL" not in col_def.upper() and not is_pk

            column = Column(
                name=col_name,
                data_type=col_type,
                is_primary_key=is_pk,
                is_nullable=is_nullable,
            )
            column_defs.append(column)

        return ParsedQuery(
            query_type=QueryType.CREATE_TABLE,
            table_name=table_name,
            raw_query=sql,
            columns=column_defs,
        )

    @classmethod
    def _parse_update(cls, sql: str) -> ParsedQuery:
        """
        Parses:
        UPDATE <table> SET col1 = val1, col2 = val2 [WHERE <cond>]
        """
        pattern = re.compile(
            r"^UPDATE\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+SET\s+(.+?)(?:\s+WHERE\s+(.+))?$",
            re.IGNORECASE,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed UPDATE query syntax: '{sql}'")

        table_name, set_clause, where_clause = match.groups()
        assignments = {}

        for item in set_clause.split(","):
            if "=" not in item:
                raise ValueError(f"Invalid assignment in SET clause: '{item}'")
            col, val = item.split("=", 1)
            col = col.strip()
            val = CompoundCondition._parse_literal(val.strip())
            assignments[col] = val

        where_cond = CompoundCondition.parse(where_clause) if where_clause else None

        return ParsedQuery(
            query_type=QueryType.UPDATE,
            table_name=table_name,
            raw_query=sql,
            update_assignments=assignments,
            where_condition=where_cond,
        )

    @classmethod
    def _parse_delete(cls, sql: str) -> ParsedQuery:
        """
        Parses:
        DELETE FROM <table> [WHERE <cond>]
        """
        pattern = re.compile(
            r"^DELETE\s+FROM\s+([a-zA-Z_][a-zA-Z0-9_]*)(?:\s+WHERE\s+(.+))?$",
            re.IGNORECASE,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed DELETE FROM query syntax: '{sql}'")

        table_name, where_clause = match.groups()
        where_cond = CompoundCondition.parse(where_clause) if where_clause else None

        return ParsedQuery(
            query_type=QueryType.DELETE,
            table_name=table_name,
            raw_query=sql,
            where_condition=where_cond,
        )

    @classmethod
    def _parse_drop_table(cls, sql: str) -> ParsedQuery:
        """Parses: DROP TABLE <table>"""
        pattern = re.compile(r"^DROP\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*)$", re.IGNORECASE)
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed DROP TABLE query syntax: '{sql}'")

        table_name = match.group(1)
        return ParsedQuery(
            query_type=QueryType.DROP_TABLE,
            table_name=table_name,
            raw_query=sql,
        )

    @classmethod
    def _parse_create_index(cls, sql: str) -> ParsedQuery:
        """
        Parses:
        CREATE INDEX ON <table> (<col>) USING HASH|BST
        or CREATE INDEX [idx_name] ON <table> (<col>) [USING HASH|BST]
        """
        pattern = re.compile(
            r"^CREATE\s+INDEX\s+(?:[a-zA-Z_][a-zA-Z0-9_]*\s+)?ON\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*"
            r"\(([a-zA-Z_][a-zA-Z0-9_]*)\)(?:\s+USING\s+(HASH|BST))?$",
            re.IGNORECASE,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed CREATE INDEX syntax: '{sql}'. Format: CREATE INDEX ON <table> (<col>) USING HASH|BST")

        table_name, col_name, idx_type = match.groups()
        index_type = (idx_type or "HASH").upper()

        return ParsedQuery(
            query_type=QueryType.CREATE_INDEX,
            table_name=table_name,
            raw_query=sql,
            columns=[col_name],
            index_type=index_type,
        )

    @classmethod
    def _parse_drop_index(cls, sql: str) -> ParsedQuery:
        """Parses: DROP INDEX <col> ON <table>"""
        pattern = re.compile(
            r"^DROP\s+INDEX\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+ON\s+([a-zA-Z_][a-zA-Z0-9_]*)$",
            re.IGNORECASE,
        )
        match = pattern.match(sql)
        if not match:
            raise ValueError(f"Malformed DROP INDEX syntax: '{sql}'. Format: DROP INDEX <col> ON <table>")

        col_name, table_name = match.groups()
        return ParsedQuery(
            query_type=QueryType.DROP_INDEX,
            table_name=table_name,
            raw_query=sql,
            columns=[col_name],
        )

    @classmethod
    def _split_values_respecting_quotes(cls, vals_str: str) -> List[Any]:
        """Splits comma-separated values inside parentheses, ignoring commas inside quotes."""
        values = []
        current = []
        in_quote = False
        quote_char = ""

        for ch in vals_str:
            if ch in ("'", '"'):
                if not in_quote:
                    in_quote = True
                    quote_char = ch
                elif quote_char == ch:
                    in_quote = False
                current.append(ch)
            elif ch == "," and not in_quote:
                val_text = "".join(current).strip()
                values.append(CompoundCondition._parse_literal(val_text))
                current = []
            else:
                current.append(ch)

        if current:
            val_text = "".join(current).strip()
            values.append(CompoundCondition._parse_literal(val_text))

        return values
