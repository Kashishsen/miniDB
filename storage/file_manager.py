"""
MiniDB - Storage Layer
Module: file_manager.py
Description: Safe filesystem operations, atomic JSON file writes, and directory management.
Educational Purpose: Prevents accidental data corruption during saves by using
atomic write-then-rename techniques and robust exception handling.
"""

import os
import json
import shutil
from typing import Any, Optional, Dict


class FileManager:
    """Handles low-level file and directory I/O safely."""

    @staticmethod
    def ensure_dir(path: str) -> str:
        """Creates directory if it doesn't already exist."""
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def read_json(file_path: str) -> Optional[Dict[str, Any]]:
        """
        Reads and parses a JSON file safely.
        Returns parsed dict/list or None if file doesn't exist or is corrupted.
        """
        if not os.path.exists(file_path):
            return None

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            # Corrupted JSON handling
            print(f"[FileManager Warning] Failed to read JSON from '{file_path}': {e}")
            return None

    @staticmethod
    def write_json(file_path: str, data: Any, indent: int = 2) -> bool:
        """
        Writes data to JSON atomically:
        Writes to a temporary file first, then atomically replaces target file.
        """
        dir_name = os.path.dirname(file_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)

        temp_path = f"{file_path}.tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=indent, default=str)

            # Atomic replacement
            if os.path.exists(file_path):
                os.replace(temp_path, file_path)
            else:
                os.rename(temp_path, file_path)
            return True

        except Exception as e:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
            raise IOError(f"Failed to write JSON to '{file_path}': {e}") from e

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Safely removes a file if it exists."""
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                return True
            except OSError as e:
                print(f"[FileManager Error] Could not delete '{file_path}': {e}")
                return False
        return False

    @staticmethod
    def delete_directory(dir_path: str) -> bool:
        """Safely removes a directory and all its contents."""
        if os.path.exists(dir_path) and os.path.isdir(dir_path):
            try:
                shutil.rmtree(dir_path)
                return True
            except OSError as e:
                print(f"[FileManager Error] Could not delete dir '{dir_path}': {e}")
                return False
        return False

    @staticmethod
    def list_subdirectories(parent_dir: str) -> list:
        """Returns names of subdirectories in parent_dir."""
        if not os.path.exists(parent_dir):
            return []
        return [
            entry.name for entry in os.scandir(parent_dir) if entry.is_dir()
        ]
