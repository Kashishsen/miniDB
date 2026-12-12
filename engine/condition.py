"""
MiniDB - Query Engine
Module: condition.py
Description: Evaluates SQL WHERE conditions against records.
Educational Purpose: Demonstrates lexical tokenization of boolean expressions,
operator parsing (=, !=, <, <=, >, >=, LIKE), and boolean composition (AND, OR).
"""

import re
from typing import Any, Callable, List, Optional
from core.record import Record


class Condition:
    """Represents a single binary condition: <column> <operator> <literal>."""

    SUPPORTED_OPS = ["<=", ">=", "!=", "<>", "=", "<", ">", "LIKE"]

    def __init__(self, column: str, operator: str, literal: Any):
        self.column: str = column.strip()
        self.operator: str = operator.strip().upper()
        self.literal: Any = literal

    def evaluate(self, record: Record) -> bool:
        """Evaluates whether the record satisfies this condition."""
        val = record.get(self.column)
        if val is None and self.literal is not None:
            return False

        # Attempt type-coercion based on record's field type
        target = self.literal
        if val is not None and not isinstance(target, type(val)):
            try:
                if isinstance(val, int):
                    target = int(target)
                elif isinstance(val, float):
                    target = float(target)
                elif isinstance(val, bool):
                    target = str(target).lower() in ("true", "1", "yes")
                elif isinstance(val, str):
                    target = str(target)
            except (ValueError, TypeError):
                pass

        try:
            if self.operator == "=":
                return val == target
            elif self.operator in ("!=", "<>"):
                return val != target
            elif self.operator == "<":
                return val < target
            elif self.operator == "<=":
                return val <= target
            elif self.operator == ">":
                return val > target
            elif self.operator == ">=":
                return val >= target
            elif self.operator == "LIKE":
                # Convert SQL LIKE wildcard (% and _) to regex
                pattern = str(target).replace("%", ".*").replace("_", ".")
                regex = re.compile(f"^{pattern}$", re.IGNORECASE)
                return bool(regex.match(str(val)))
        except TypeError:
            # Fallback to string comparison if types cannot be compared directly
            str_val = str(val)
            str_target = str(target)
            if self.operator == "=":
                return str_val == str_target
            elif self.operator in ("!=", "<>"):
                return str_val != str_target
            elif self.operator == "<":
                return str_val < str_target
            elif self.operator == "<=":
                return str_val <= str_target
            elif self.operator == ">":
                return str_val > str_target
            elif self.operator == ">=":
                return str_val >= str_target

        return False

    def __repr__(self) -> str:
        return f"Condition({self.column} {self.operator} {repr(self.literal)})"


class CompoundCondition:
    """Manages a collection of conditions combined via AND or OR."""

    def __init__(self, conditions: List[Condition], connector: str = "AND"):
        self.conditions: List[Condition] = conditions
        self.connector: str = connector.upper()  # 'AND' or 'OR'

    def evaluate(self, record: Record) -> bool:
        if not self.conditions:
            return True

        if self.connector == "OR":
            return any(cond.evaluate(record) for cond in self.conditions)
        else:
            return all(cond.evaluate(record) for cond in self.conditions)

    @classmethod
    def parse(cls, where_clause: str) -> "CompoundCondition":
        """
        Parses a raw WHERE clause string into a CompoundCondition.
        Supports:
          col = 5
          col > 10 AND status = 'active'
          age < 25 OR gpa >= 3.8
        """
        raw = where_clause.strip()
        if not raw:
            return cls([])

        # Determine connector: AND or OR
        if " OR " in raw.upper():
            connector = "OR"
            parts = re.split(r"\s+OR\s+", raw, flags=re.IGNORECASE)
        else:
            connector = "AND"
            parts = re.split(r"\s+AND\s+", raw, flags=re.IGNORECASE)

        parsed_conds = []
        # Regex to capture: <col> <operator> <literal>
        cond_pattern = re.compile(
            r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*(<=|>=|!=|<>|=|<|>|LIKE)\s*(.+?)\s*$",
            re.IGNORECASE,
        )

        for part in parts:
            part = part.strip()
            match = cond_pattern.match(part)
            if not match:
                raise ValueError(f"Invalid condition syntax in WHERE clause: '{part}'")

            col, op, raw_lit = match.groups()
            raw_lit = raw_lit.strip()

            # Parse literal (strip quotes or cast number/bool)
            literal = cls._parse_literal(raw_lit)
            parsed_conds.append(Condition(col, op, literal))

        return cls(parsed_conds, connector)

    @staticmethod
    def _parse_literal(text: str) -> Any:
        """Strips quotes or casts string literal to appropriate primitive type."""
        # Check quoted string: 'hello' or "hello"
        if (text.startswith("'") and text.endswith("'")) or (text.startswith('"') and text.endswith('"')):
            return text[1:-1]

        lower = text.lower()
        if lower == "true":
            return True
        if lower == "false":
            return False
        if lower == "null":
            return None

        # Check int
        try:
            return int(text)
        except ValueError:
            pass

        # Check float
        try:
            return float(text)
        except ValueError:
            pass

        return text

    def __repr__(self) -> str:
        cond_str = f" {self.connector} ".join(repr(c) for c in self.conditions)
        return f"CompoundCondition({cond_str})"
