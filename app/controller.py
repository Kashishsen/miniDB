"""
MiniDB - Application Layer
Module: controller.py
Description: Central application controller mediating between the GUI and core engine.
Educational Purpose: Implements the Controller / Facade pattern to maintain state,
coordinate file persistence, handle transactions, and dispatch UI updates.
"""

from typing import Any, Callable, Dict, List, Optional
from core.database import Database
from core.table import Table
from core.schema import Schema
from core.column import Column, DataType
from core.record import Record
from storage.database_storage import DatabaseStorage
from engine.query_executor import QueryExecutor, QueryResult


class AppController:
    """Central Controller managing database lifecycle, queries, and UI events."""

    def __init__(self, base_storage_dir: Optional[str] = None):
        self.storage: DatabaseStorage = DatabaseStorage(base_dir=base_storage_dir)
        self.query_executor: QueryExecutor = QueryExecutor()
        self.active_db: Optional[Database] = None
        self._listeners: List[Callable[[str, Any], None]] = []

    # =========================================================================
    # Observer / Event Dispatching
    # =========================================================================

    def register_listener(self, callback: Callable[[str, Any], None]) -> None:
        """Subscribes a listener to receive state change notifications."""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def _notify(self, event_name: str, payload: Any = None) -> None:
        """Broadcasts event to all registered UI views."""
        for listener in self._listeners:
            try:
                listener(event_name, payload)
            except Exception as e:
                print(f"[AppController Error] Listener error for '{event_name}': {e}")

    # =========================================================================
    # Database Operations
    # =========================================================================

    def create_database(self, name: str, description: str = "") -> Database:
        """Creates and opens a new database, saving it to disk."""
        db_name = name.strip()
        if not db_name:
            raise ValueError("Database name cannot be blank")

        if self.storage.database_exists(db_name):
            raise ValueError(f"A database named '{db_name}' already exists on disk")

        new_db = Database(name=db_name, description=description)
        self.storage.save_database(new_db)
        self.active_db = new_db

        self.query_executor.operation_queue.enqueue({
            "action": "CREATE_DB",
            "table": "N/A",
            "status": "SUCCESS",
            "message": f"Database '{db_name}' created",
            "time": "Just now",
        })

        self._notify("DATABASE_CHANGED", self.active_db)
        return new_db

    def open_database(self, name: str) -> Optional[Database]:
        """Loads an existing database from disk and sets it as active."""
        db = self.storage.load_database(name)
        if db is not None:
            self.active_db = db
            self.query_executor.operation_queue.enqueue({
                "action": "OPEN_DB",
                "table": "N/A",
                "status": "SUCCESS",
                "message": f"Opened database '{name}'",
                "time": "Just now",
            })
            self._notify("DATABASE_CHANGED", self.active_db)
            return db
        return None

    def close_database(self) -> None:
        """Saves active database state and unloads it from memory."""
        if self.active_db is not None:
            self.storage.save_database(self.active_db)
            db_name = self.active_db.name
            self.active_db = None
            self.query_executor.operation_queue.enqueue({
                "action": "CLOSE_DB",
                "table": "N/A",
                "status": "INFO",
                "message": f"Closed database '{db_name}'",
                "time": "Just now",
            })
            self._notify("DATABASE_CHANGED", None)

    def delete_database(self, name: str) -> bool:
        """Deletes database files from disk."""
        if self.active_db and self.active_db.name.lower() == name.lower():
            self.active_db = None

        success = self.storage.delete_database(name)
        if success:
            self.query_executor.operation_queue.enqueue({
                "action": "DELETE_DB",
                "table": "N/A",
                "status": "SUCCESS",
                "message": f"Deleted database '{name}'",
                "time": "Just now",
            })
            self._notify("DATABASE_CHANGED", self.active_db)
        return success

    def list_databases(self) -> List[Dict[str, Any]]:
        """Returns metadata list of all available databases."""
        return self.storage.list_databases()

    # =========================================================================
    # Table Operations
    # =========================================================================

    def create_table(self, name: str, schema: Schema) -> Table:
        """Creates a table in the active database and saves to disk."""
        if self.active_db is None:
            raise ValueError("No active database opened")

        table = self.active_db.create_table(name, schema)
        self.storage.save_table(self.active_db.name, table)

        self.query_executor.operation_queue.enqueue({
            "action": "CREATE_TABLE",
            "table": name,
            "status": "SUCCESS",
            "message": f"Created table '{name}'",
            "time": "Just now",
        })
        self._notify("TABLE_CREATED", table)
        return table

    def drop_table(self, name: str) -> bool:
        """Drops a table from the active database and deletes its file."""
        if self.active_db is None:
            raise ValueError("No active database opened")

        success = self.active_db.drop_table(name)
        if success:
            self.storage.delete_table(self.active_db.name, name)
            self.query_executor.operation_queue.enqueue({
                "action": "DROP_TABLE",
                "table": name,
                "status": "SUCCESS",
                "message": f"Dropped table '{name}'",
                "time": "Just now",
            })
            self._notify("TABLE_DROPPED", name)
        return success

    def get_table(self, name: str) -> Optional[Table]:
        if self.active_db is None:
            return None
        return self.active_db.get_table(name)

    # =========================================================================
    # Record CRUD Operations
    # =========================================================================

    def insert_record(self, table_name: str, record_dict: Dict[str, Any]) -> Record:
        """Inserts record into table and persists changes."""
        if self.active_db is None:
            raise ValueError("No active database opened")

        table = self.active_db.get_table(table_name)
        if table is None:
            raise ValueError(f"Table '{table_name}' does not exist")

        rec = table.insert(record_dict)
        self.storage.save_table(self.active_db.name, table)

        self._notify("RECORD_CHANGED", table_name)
        return rec

    def update_record_by_pk(self, table_name: str, pk_col: str, pk_val: Any, update_dict: Dict[str, Any]) -> int:
        """Updates a specific record identified by primary key."""
        if self.active_db is None:
            raise ValueError("No active database opened")

        table = self.active_db.get_table(table_name)
        if table is None:
            raise ValueError(f"Table '{table_name}' does not exist")

        predicate = lambda r: str(r.get(pk_col)) == str(pk_val)
        updated = table.update(predicate, update_dict)
        if updated > 0:
            self.storage.save_table(self.active_db.name, table)
            self._notify("RECORD_CHANGED", table_name)
        return updated

    def delete_record_by_pk(self, table_name: str, pk_col: str, pk_val: Any) -> int:
        """Deletes a record identified by primary key."""
        if self.active_db is None:
            raise ValueError("No active database opened")

        table = self.active_db.get_table(table_name)
        if table is None:
            raise ValueError(f"Table '{table_name}' does not exist")

        predicate = lambda r: str(r.get(pk_col)) == str(pk_val)
        deleted = table.delete(predicate)
        if deleted > 0:
            self.storage.save_table(self.active_db.name, table)
            self._notify("RECORD_CHANGED", table_name)
        return deleted

    # =========================================================================
    # SQL Query Execution
    # =========================================================================

    def execute_query(self, sql_query: str) -> QueryResult:
        """Executes SQL query, automatically saving disk changes if modifying."""
        result = self.query_executor.execute(sql_query, self.active_db)

        # If data was modified and execution succeeded, persist database
        if result.success and self.active_db is not None:
            first_word = sql_query.strip().split()[0].upper()
            if first_word in ("INSERT", "UPDATE", "DELETE", "CREATE", "DROP"):
                self.storage.save_database(self.active_db)
                self._notify("RECORD_CHANGED", None)

        return result

    # =========================================================================
    # Sample Dataset Generator (Academic Demo)
    # =========================================================================

    def create_sample_database(self) -> Database:
        """Creates CollegeDB with Students and Courses tables populated with sample data."""
        db_name = "CollegeDB"
        if self.storage.database_exists(db_name):
            self.open_database(db_name)
            return self.active_db

        db = self.create_database(db_name, description="Sample University Academic Database for Viva Demo")

        # 1. Create Students Table
        students_schema = Schema([
            Column("student_id", DataType.INT, is_primary_key=True),
            Column("name", DataType.STRING, is_nullable=False),
            Column("age", DataType.INT, is_nullable=False),
            Column("gpa", DataType.FLOAT, is_nullable=False),
            Column("major", DataType.STRING, is_nullable=False),
            Column("is_active", DataType.BOOLEAN, default_value=True),
        ])
        students_table = self.create_table("Students", students_schema)

        # 2. Create Courses Table
        courses_schema = Schema([
            Column("course_code", DataType.STRING, is_primary_key=True),
            Column("title", DataType.STRING, is_nullable=False),
            Column("credits", DataType.INT, is_nullable=False),
            Column("instructor", DataType.STRING, is_nullable=False),
        ])
        courses_table = self.create_table("Courses", courses_schema)

        # 3. Populate Students
        sample_students = [
            {"student_id": 101, "name": "Aarav Sharma", "age": 20, "gpa": 3.85, "major": "Computer Science", "is_active": True},
            {"student_id": 102, "name": "Diya Patel", "age": 21, "gpa": 3.92, "major": "Data Analytics", "is_active": True},
            {"student_id": 103, "name": "Rohan Verma", "age": 19, "gpa": 3.20, "major": "Computer Applications", "is_active": True},
            {"student_id": 104, "name": "Ananya Sen", "age": 22, "gpa": 3.75, "major": "Information Tech", "is_active": False},
            {"student_id": 105, "name": "Karan Malhotra", "age": 20, "gpa": 3.45, "major": "Computer Science", "is_active": True},
            {"student_id": 106, "name": "Sneha Roy", "age": 21, "gpa": 3.68, "major": "Software Eng", "is_active": True},
            {"student_id": 107, "name": "Vikram Rao", "age": 23, "gpa": 2.95, "major": "Computer Applications", "is_active": False},
            {"student_id": 108, "name": "Pooja Hegde", "age": 20, "gpa": 3.88, "major": "Data Analytics", "is_active": True},
        ]
        for s in sample_students:
            students_table.insert(s)

        # 4. Populate Courses
        sample_courses = [
            {"course_code": "CS201", "title": "Data Structures & Algorithms", "credits": 4, "instructor": "Dr. Mehta"},
            {"course_code": "CS202", "title": "Database Management Systems", "credits": 4, "instructor": "Prof. Singhal"},
            {"course_code": "CS203", "title": "Object Oriented Programming", "credits": 3, "instructor": "Dr. Sen"},
            {"course_code": "CS204", "title": "Web Application Development", "credits": 3, "instructor": "Prof. Joshi"},
        ]
        for c in sample_courses:
            courses_table.insert(c)

        # Add BST Index on Students(gpa) for range search demo
        students_table.index_manager.create_index("gpa", "BST")
        students_table.index_manager.rebuild_all(students_table.records.to_list())

        self.storage.save_database(db)
        self._notify("DATABASE_CHANGED", self.active_db)
        return db

    # =========================================================================
    # Diagnostics & Feeds
    # =========================================================================

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Calculates KPI statistics for the dashboard view."""
        all_dbs = self.list_databases()
        total_dbs = len(all_dbs)
        active_tables = len(self.active_db.tables) if self.active_db else 0
        active_records = self.active_db.total_records() if self.active_db else 0

        return {
            "total_databases": total_dbs,
            "active_db_name": self.active_db.name if self.active_db else "None (No DB Open)",
            "active_tables": active_tables,
            "active_records": active_records,
            "query_history_count": len(self.query_executor.history_stack),
            "operations_count": len(self.query_executor.operation_queue),
        }

    def get_recent_queries(self) -> List[str]:
        """Returns query history from custom Stack."""
        return self.query_executor.history_stack.to_list()

    def get_recent_operations(self) -> List[Dict[str, Any]]:
        """Returns operation log from custom Queue."""
        return self.query_executor.operation_queue.to_list()
