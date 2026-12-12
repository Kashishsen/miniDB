"""
MiniDB - Storage Layer
Module: database_storage.py
Description: High-level database persistence manager orchestrating JSON storage.
Educational Purpose: Implements file-per-table persistent storage architecture.
Ensures data survives application restarts without external database servers.
"""

import os
from typing import Any, Dict, List, Optional
from core.database import Database
from core.table import Table
from storage.file_manager import FileManager
from storage.serialization import Serialization


class DatabaseStorage:
    """Manages reading and writing databases to the local filesystem."""

    def __init__(self, base_dir: Optional[str] = None):
        if base_dir is None:
            # Default to <MiniDB_root>/data/databases
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            self.base_dir: str = os.path.join(project_root, "data", "databases")
        else:
            self.base_dir = os.path.abspath(base_dir)

        FileManager.ensure_dir(self.base_dir)

    def _get_db_dir(self, db_name: str) -> str:
        """Returns directory path for a database."""
        return os.path.join(self.base_dir, db_name.strip())

    def _get_meta_file(self, db_name: str) -> str:
        """Returns path to database.json metadata file."""
        return os.path.join(self._get_db_dir(db_name), "database.json")

    def _get_table_file(self, db_name: str, table_name: str) -> str:
        """Returns path to <TableName>.json file."""
        return os.path.join(self._get_db_dir(db_name), f"{table_name.strip()}.json")

    def database_exists(self, db_name: str) -> bool:
        """Checks if database directory and metadata file exist."""
        return os.path.exists(self._get_meta_file(db_name))

    def save_database(self, database: Database) -> bool:
        """
        Saves the entire database:
        1. Creates database directory if needed.
        2. Writes database.json metadata.
        3. Writes each table to its own <TableName>.json file.
        """
        db_dir = self._get_db_dir(database.name)
        FileManager.ensure_dir(db_dir)

        # 1. Write metadata
        meta_data = Serialization.serialize_database_meta(database)
        FileManager.write_json(self._get_meta_file(database.name), meta_data)

        # 2. Write each table
        for table in database.tables.values():
            self.save_table(database.name, table)

        return True

    def save_table(self, db_name: str, table: Table) -> bool:
        """Saves a single table and updates database.json table list."""
        table_path = self._get_table_file(db_name, table.name)
        table_data = Serialization.serialize_table(table)
        FileManager.write_json(table_path, table_data)

        # Update metadata if meta file exists
        meta_file = self._get_meta_file(db_name)
        meta = FileManager.read_json(meta_file)
        if meta is not None:
            table_list = meta.get("tables", [])
            if table.name not in table_list:
                table_list.append(table.name)
                meta["tables"] = table_list
                FileManager.write_json(meta_file, meta)

        return True

    def delete_table(self, db_name: str, table_name: str) -> bool:
        """Deletes table JSON file and updates database.json metadata."""
        table_path = self._get_table_file(db_name, table_name)
        FileManager.delete_file(table_path)

        meta_file = self._get_meta_file(db_name)
        meta = FileManager.read_json(meta_file)
        if meta is not None:
            table_list = meta.get("tables", [])
            table_list = [t for t in table_list if t.lower() != table_name.lower()]
            meta["tables"] = table_list
            FileManager.write_json(meta_file, meta)

        return True

    def load_database(self, db_name: str) -> Optional[Database]:
        """
        Loads database and all its tables from JSON files on disk.
        Returns Database instance or None if not found or corrupted.
        """
        meta_path = self._get_meta_file(db_name)
        meta_data = FileManager.read_json(meta_path)
        if meta_data is None:
            return None

        database = Serialization.deserialize_database_meta(meta_data)

        # Load each table listed in metadata or found on disk
        table_names = meta_data.get("tables", [])
        for tbl_name in table_names:
            tbl_path = self._get_table_file(db_name, tbl_name)
            tbl_data = FileManager.read_json(tbl_path)
            if tbl_data is not None:
                try:
                    table = Serialization.deserialize_table(tbl_data)
                    database.tables[table.name.lower()] = table
                except Exception as e:
                    print(f"[DatabaseStorage Error] Corrupted table '{tbl_name}' in '{db_name}': {e}")

        return database

    def delete_database(self, db_name: str) -> bool:
        """Deletes the entire database directory and all table files."""
        db_dir = self._get_db_dir(db_name)
        return FileManager.delete_directory(db_dir)

    def list_databases(self) -> List[Dict[str, Any]]:
        """
        Scans base_dir and returns metadata summaries for all available databases.
        """
        databases_info = []
        subdirs = FileManager.list_subdirectories(self.base_dir)

        for subdir_name in subdirs:
            meta_path = self._get_meta_file(subdir_name)
            meta_data = FileManager.read_json(meta_path)

            if meta_data is not None:
                # Count records across all table files
                tbl_list = meta_data.get("tables", [])
                total_recs = 0
                for tbl_name in tbl_list:
                    tbl_path = self._get_table_file(subdir_name, tbl_name)
                    tbl_data = FileManager.read_json(tbl_path)
                    if tbl_data and "records" in tbl_data:
                        total_recs += len(tbl_data["records"])

                databases_info.append({
                    "name": meta_data.get("name", subdir_name),
                    "description": meta_data.get("description", ""),
                    "created_at": meta_data.get("created_at", "N/A"),
                    "table_count": len(tbl_list),
                    "record_count": total_recs,
                    "tables": tbl_list,
                })

        return databases_info
