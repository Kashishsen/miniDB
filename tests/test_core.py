"""
Tests for Core Domain Models: Column, Record, Schema, Table, Database.
"""

import pytest
from core.column import Column, DataType
from core.record import Record
from core.schema import Schema
from core.table import Table
from core.database import Database


def test_column_validation_and_casting():
    col_int = Column("age", DataType.INT, is_nullable=False)
    assert col_int.validate_and_cast("25") == 25

    with pytest.raises(ValueError):
        col_int.validate_and_cast(None)  # Not nullable

    col_str = Column("name", DataType.STRING, is_primary_key=True)
    assert not col_str.is_nullable
    assert col_str.validate_and_cast("Alice") == "Alice"


def test_schema_and_primary_key_uniqueness():
    schema = Schema([
        Column("id", DataType.INT, is_primary_key=True),
        Column("title", DataType.STRING),
    ])
    assert schema.primary_key == "id"
    assert schema.has_column("title")

    # Table creation and record insertion
    table = Table("Books", schema)
    r1 = table.insert({"id": 1, "title": "Algorithms Book"})
    assert r1.get("id") == 1
    assert len(table) == 1

    # Inserting duplicate PK must raise ValueError
    with pytest.raises(ValueError, match="Duplicate primary key"):
        table.insert({"id": 1, "title": "Another Book"})


def test_table_crud_operations():
    schema = Schema([
        Column("code", DataType.STRING, is_primary_key=True),
        Column("price", DataType.FLOAT),
        Column("stock", DataType.INT),
    ])
    table = Table("Items", schema)

    table.insert({"code": "A100", "price": 19.99, "stock": 50})
    table.insert({"code": "B200", "price": 49.99, "stock": 10})
    table.insert({"code": "C300", "price": 9.99, "stock": 100})

    assert len(table) == 3

    # Select with predicate
    cheap_items = table.select(predicate=lambda r: r.get("price") < 20.0)
    assert len(cheap_items) == 2

    # Update
    updated = table.update(predicate=lambda r: r.get("code") == "A100", update_values={"price": 24.99})
    assert updated == 1
    assert table.get_by_pk("A100").get("price") == 24.99

    # Delete
    deleted = table.delete(predicate=lambda r: r.get("code") == "C300")
    assert deleted == 1
    assert len(table) == 2
    assert table.get_by_pk("C300") is None


def test_database_table_management():
    db = Database("ShopDB")
    schema = Schema([Column("id", DataType.INT, is_primary_key=True)])

    db.create_table("Users", schema)
    assert db.has_table("Users")
    assert "Users" in db.list_tables()

    db.drop_table("Users")
    assert not db.has_table("Users")
