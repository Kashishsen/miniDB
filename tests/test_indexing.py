"""
Tests for Indexing Layer: HashIndex, BSTIndex, and IndexManager.
"""

from core.schema import Schema
from core.column import Column, DataType
from core.table import Table
from indexing.index_manager import HashIndex, BSTIndex, IndexType


def test_hash_index_lookup():
    idx = HashIndex("student_id")
    r1 = {"student_id": 101, "name": "Alice"}
    r2 = {"student_id": 102, "name": "Bob"}

    idx.add(101, r1)
    idx.add(102, r2)

    found = idx.search(101)
    assert len(found) == 1
    assert found[0]["name"] == "Alice"

    idx.remove(101, r1)
    assert len(idx.search(101)) == 0


def test_bst_index_range():
    idx = BSTIndex("salary")
    for s in [30000, 45000, 60000, 75000, 90000]:
        idx.add(s, {"salary": s})

    matches = idx.range_search(40000, 80000)
    assert len(matches) == 3
    salaries = [m["salary"] for m in matches]
    assert salaries == [45000, 60000, 75000]


def test_table_index_synchronization():
    schema = Schema([
        Column("id", DataType.INT, is_primary_key=True),
        Column("dept", DataType.STRING),
    ])
    table = Table("Staff", schema)
    # Create BST index on dept
    table.index_manager.create_index("dept", IndexType.BST)

    rec = table.insert({"id": 1, "dept": "HR"})
    assert table.index_manager.has_index("dept")
    dept_idx = table.index_manager.get_index("dept")
    assert len(dept_idx.search("HR")) == 1

    # Delete record and verify index update
    table.delete(lambda r: r.get("id") == 1)
    assert len(dept_idx.search("HR")) == 0
