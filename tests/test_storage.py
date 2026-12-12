"""
Tests for JSON File Persistence & Storage Layer.
"""

import os
import shutil
import pytest
from core.database import Database
from core.schema import Schema
from core.column import Column, DataType
from storage.database_storage import DatabaseStorage


@pytest.fixture
def temp_storage(tmp_path):
    storage_dir = tmp_path / "databases"
    return DatabaseStorage(base_dir=str(storage_dir))


def test_database_persistence(temp_storage):
    db_name = "TestPersistDB"
    db = Database(name=db_name, description="Persistence test")

    schema = Schema([
        Column("id", DataType.INT, is_primary_key=True),
        Column("username", DataType.STRING),
    ])
    table = db.create_table("Accounts", schema)
    table.insert({"id": 1, "username": "admin"})
    table.insert({"id": 2, "username": "guest"})

    # Save to JSON
    temp_storage.save_database(db)
    assert temp_storage.database_exists(db_name)

    # Reload from JSON in a fresh instance
    reloaded_db = temp_storage.load_database(db_name)
    assert reloaded_db is not None
    assert reloaded_db.has_table("Accounts")

    reloaded_table = reloaded_db.get_table("Accounts")
    assert len(reloaded_table) == 2
    assert reloaded_table.get_by_pk(1).get("username") == "admin"
    assert reloaded_table.get_by_pk(2).get("username") == "guest"

    # Delete database
    assert temp_storage.delete_database(db_name)
    assert not temp_storage.database_exists(db_name)
