"""
MiniDB - Query Engine
Module: query_executor.py
Description: Executes parsed SQL queries against database tables and coordinates index acceleration.
Educational Purpose: Connects custom DSA components (Stack, Queue, HashTable, BST, Merge/Quick Sort)
to real SQL execution logic with timing benchmarks.
"""

import time
from typing import Any, Dict, List, Optional
from core.database import Database
from core.table import Table
from core.schema import Schema
from core.record import Record
from dsa.stack import Stack
from dsa.queue import Queue
from dsa.sorting import merge_sort, quick_sort
from engine.query_parser import QueryParser, ParsedQuery, QueryType
from engine.validator import QueryValidator
from indexing.index_manager import IndexType


class QueryResult:
    """Encapsulates the output of a query execution."""

    def __init__(
        self,
        success: bool,
        message: str,
        columns: Optional[List[str]] = None,
        rows: Optional[List[List[Any]]] = None,
        row_count: int = 0,
        execution_time_ns: int = 0,
        raw_query: str = "",
        used_index: Optional[str] = None,
    ):
        self.success: bool = success
        self.message: str = message
        self.columns: List[str] = columns or []
        self.rows: List[List[Any]] = rows or []
        self.row_count: int = row_count
        self.execution_time_ns: int = execution_time_ns
        self.raw_query: str = raw_query
        self.used_index: Optional[str] = used_index

    @property
    def execution_time_ms(self) -> float:
        return self.execution_time_ns / 1_000_000.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "message": self.message,
            "columns": self.columns,
            "row_count": self.row_count,
            "execution_time_ms": round(self.execution_time_ms, 4),
            "used_index": self.used_index,
        }

    def __repr__(self) -> str:
        status = "OK" if self.success else "ERROR"
        return f"QueryResult({status}: {self.message}, rows={self.row_count}, time={self.execution_time_ms:.3f}ms)"


class QueryExecutor:
    """Executes SQL queries against the active database."""

    def __init__(self):
        # Query History maintained using custom Stack data structure (LIFO)
        self.history_stack: Stack = Stack(max_capacity=100)
        # Recent Operations maintained using custom Queue data structure (FIFO)
        self.operation_queue: Queue = Queue(max_capacity=100)

    def execute(self, sql_query: str, active_db: Optional[Database]) -> QueryResult:
        """Parses, validates, and executes an SQL statement."""
        start_ns = time.perf_counter_ns()
        trimmed_sql = sql_query.strip()

        try:
            # 1. Parse SQL into AST
            parsed = QueryParser.parse(trimmed_sql)

            # 2. Semantic validation
            QueryValidator.validate(parsed, active_db)

            # 3. Route to execution handler
            qtype = parsed.query_type
            used_index_holder = [None]

            if qtype == QueryType.CREATE_TABLE:
                res = self._execute_create_table(parsed, active_db)
            elif qtype == QueryType.DROP_TABLE:
                res = self._execute_drop_table(parsed, active_db)
            elif qtype == QueryType.INSERT:
                res = self._execute_insert(parsed, active_db)
            elif qtype == QueryType.SELECT:
                res = self._execute_select(parsed, active_db, used_index_holder)
            elif qtype == QueryType.UPDATE:
                res = self._execute_update(parsed, active_db)
            elif qtype == QueryType.DELETE:
                res = self._execute_delete(parsed, active_db)
            elif qtype == QueryType.CREATE_INDEX:
                res = self._execute_create_index(parsed, active_db)
            elif qtype == QueryType.DROP_INDEX:
                res = self._execute_drop_index(parsed, active_db)
            else:
                raise ValueError(f"Unknown query type '{qtype}'")

            elapsed_ns = time.perf_counter_ns() - start_ns
            res.execution_time_ns = elapsed_ns
            res.raw_query = trimmed_sql
            res.used_index = used_index_holder[0]

            # Record in Stack and Queue
            self.history_stack.push(trimmed_sql)
            self.operation_queue.enqueue({
                "action": parsed.query_type,
                "table": parsed.table_name,
                "status": "SUCCESS",
                "message": res.message,
                "time": time.strftime("%H:%M:%S"),
            })

            return res

        except Exception as e:
            elapsed_ns = time.perf_counter_ns() - start_ns
            error_msg = str(e)
            # Log failure in queue
            self.operation_queue.enqueue({
                "action": "QUERY_ERROR",
                "table": "N/A",
                "status": "ERROR",
                "message": error_msg,
                "time": time.strftime("%H:%M:%S"),
            })

            return QueryResult(
                success=False,
                message=f"Query Execution Error: {error_msg}",
                execution_time_ns=elapsed_ns,
                raw_query=trimmed_sql,
            )

    def _execute_create_table(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        schema = Schema(parsed.columns)
        db.create_table(parsed.table_name, schema)
        return QueryResult(
            success=True,
            message=f"Table '{parsed.table_name}' created successfully with {len(schema.columns)} columns",
            columns=["Status"],
            rows=[[f"Table {parsed.table_name} created"]],
            row_count=1,
        )

    def _execute_drop_table(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        dropped = db.drop_table(parsed.table_name)
        if dropped:
            return QueryResult(
                success=True,
                message=f"Table '{parsed.table_name}' dropped successfully",
                columns=["Status"],
                rows=[[f"Table {parsed.table_name} dropped"]],
                row_count=1,
            )
        raise ValueError(f"Could not drop table '{parsed.table_name}'")

    def _execute_insert(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        table = db.get_table(parsed.table_name)
        record_dict = {}

        if parsed.columns:
            for col, val in zip(parsed.columns, parsed.values):
                record_dict[col] = val
        else:
            for col_name, val in zip(table.schema.column_names(), parsed.values):
                record_dict[col_name] = val

        inserted_record = table.insert(record_dict)
        return QueryResult(
            success=True,
            message=f"1 record inserted into '{table.name}' (Row ID: {inserted_record.row_id})",
            columns=table.schema.column_names(),
            rows=[[inserted_record.get(c) for c in table.schema.column_names()]],
            row_count=1,
        )

    def _execute_select(
        self, parsed: ParsedQuery, db: Database, used_index_holder: List[Optional[str]]
    ) -> QueryResult:
        table = db.get_table(parsed.table_name)
        where_cond = parsed.where_condition
        candidate_records: List[Record] = []

        # 1. Check if index acceleration can be used
        index_used = False
        if where_cond and len(where_cond.conditions) == 1 and where_cond.connector == "AND":
            cond = where_cond.conditions[0]
            col_name = cond.column
            idx = table.index_manager.get_index(col_name)

            if idx is not None and cond.operator == "=":
                # O(1) Hash / O(log N) BST Index equality match
                candidate_records = idx.search(cond.literal)
                used_index_holder[0] = f"{idx.index_type} Index on '{col_name}'"
                index_used = True

        if not index_used:
            # Full table scan via DoublyLinkedList
            if where_cond:
                candidate_records = [r for r in table.records if where_cond.evaluate(r)]
            else:
                candidate_records = table.to_list()

        # 2. Apply ORDER BY if requested
        if parsed.order_by_col:
            is_asc = (parsed.order_by_dir == "ASC")
            # Apply custom merge_sort (stable, O(N log N))
            sort_res = merge_sort(candidate_records, key_extractor=parsed.order_by_col, ascending=is_asc)
            candidate_records = sort_res.sorted_items

        # 3. Column Projection
        if parsed.columns == ["*"]:
            output_cols = table.schema.column_names()
        else:
            output_cols = parsed.columns

        output_rows = [
            [rec.get(col) for col in output_cols]
            for rec in candidate_records
        ]

        idx_info = f" [Accelerated by {used_index_holder[0]}]" if used_index_holder[0] else ""
        return QueryResult(
            success=True,
            message=f"Query returned {len(output_rows)} row(s){idx_info}",
            columns=output_cols,
            rows=output_rows,
            row_count=len(output_rows),
        )

    def _execute_update(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        table = db.get_table(parsed.table_name)
        predicate = parsed.where_condition.evaluate if parsed.where_condition else (lambda r: True)
        count = table.update(predicate, parsed.update_assignments)

        return QueryResult(
            success=True,
            message=f"{count} row(s) updated in table '{table.name}'",
            columns=["UpdatedRows"],
            rows=[[count]],
            row_count=count,
        )

    def _execute_delete(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        table = db.get_table(parsed.table_name)
        predicate = parsed.where_condition.evaluate if parsed.where_condition else (lambda r: True)
        count = table.delete(predicate)

        return QueryResult(
            success=True,
            message=f"{count} row(s) deleted from table '{table.name}'",
            columns=["DeletedRows"],
            rows=[[count]],
            row_count=count,
        )

    def _execute_create_index(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        table = db.get_table(parsed.table_name)
        col_name = parsed.columns[0]
        idx_type = parsed.index_type or IndexType.HASH

        index = table.index_manager.create_index(col_name, idx_type)
        # Populate newly created index with existing records
        for rec in table.records:
            index.add(rec.get(col_name), rec)

        return QueryResult(
            success=True,
            message=f"{idx_type} Index created successfully on column '{col_name}' in table '{table.name}'",
            columns=["IndexInfo"],
            rows=[[f"{idx_type} index on {col_name} ({len(index)} keys)"]],
            row_count=1,
        )

    def _execute_drop_index(self, parsed: ParsedQuery, db: Database) -> QueryResult:
        table = db.get_table(parsed.table_name)
        col_name = parsed.columns[0]
        dropped = table.index_manager.drop_index(col_name)

        if dropped:
            return QueryResult(
                success=True,
                message=f"Index on '{col_name}' dropped successfully from table '{table.name}'",
                columns=["Status"],
                rows=[[f"Index dropped from {col_name}"]],
                row_count=1,
            )
        raise ValueError(f"Failed to drop index on '{col_name}'")
