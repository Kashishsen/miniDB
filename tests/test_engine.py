"""
Tests for Query Engine: Condition evaluator, Parser, Validator, and QueryExecutor.
"""

import pytest
from core.database import Database
from engine.condition import CompoundCondition
from engine.query_parser import QueryParser, QueryType
from engine.query_executor import QueryExecutor


def test_where_conditions():
    cond = CompoundCondition.parse("age >= 18 AND status = 'active'")
    from core.record import Record
    r1 = Record({"age": 20, "status": "active"})
    r2 = Record({"age": 16, "status": "active"})
    r3 = Record({"age": 25, "status": "pending"})

    assert cond.evaluate(r1) is True
    assert cond.evaluate(r2) is False
    assert cond.evaluate(r3) is False

    cond_like = CompoundCondition.parse("name LIKE 'John%'")
    assert cond_like.evaluate(Record({"name": "Johnny"})) is True
    assert cond_like.evaluate(Record({"name": "Alice"})) is False


def test_query_parser():
    # CREATE TABLE
    q1 = QueryParser.parse("CREATE TABLE Students (id INT PRIMARY KEY, name STRING, gpa FLOAT)")
    assert q1.query_type == QueryType.CREATE_TABLE
    assert q1.table_name == "Students"
    assert len(q1.columns) == 3

    # INSERT
    q2 = QueryParser.parse("INSERT INTO Students (id, name, gpa) VALUES (101, 'Aarav', 3.8)")
    assert q2.query_type == QueryType.INSERT
    assert q2.values == [101, "Aarav", 3.8]

    # SELECT
    q3 = QueryParser.parse("SELECT name, gpa FROM Students WHERE gpa > 3.5 ORDER BY gpa DESC")
    assert q3.query_type == QueryType.SELECT
    assert q3.columns == ["name", "gpa"]
    assert q3.order_by_col == "gpa"
    assert q3.order_by_dir == "DESC"

    # UPDATE
    q4 = QueryParser.parse("UPDATE Students SET gpa = 4.0 WHERE id = 101")
    assert q4.query_type == QueryType.UPDATE
    assert q4.update_assignments == {"gpa": 4.0}

    # DELETE
    q5 = QueryParser.parse("DELETE FROM Students WHERE id = 101")
    assert q5.query_type == QueryType.DELETE


def test_query_executor_end_to_end():
    db = Database("School")
    executor = QueryExecutor()

    # 1. CREATE TABLE
    res1 = executor.execute("CREATE TABLE Marks (roll INT PRIMARY KEY, score FLOAT)", db)
    assert res1.success

    # 2. INSERT
    res2 = executor.execute("INSERT INTO Marks VALUES (1, 85.5)", db)
    assert res2.success
    res3 = executor.execute("INSERT INTO Marks VALUES (2, 92.0)", db)
    assert res3.success

    # 3. SELECT
    res4 = executor.execute("SELECT * FROM Marks WHERE score > 90.0", db)
    assert res4.success
    assert res4.row_count == 1
    assert res4.rows[0][0] == 2

    # 4. UPDATE
    res5 = executor.execute("UPDATE Marks SET score = 95.0 WHERE roll = 1", db)
    assert res5.success

    # 5. SELECT updated
    res6 = executor.execute("SELECT score FROM Marks WHERE roll = 1", db)
    assert res6.rows[0][0] == 95.0

    # 6. DELETE
    res7 = executor.execute("DELETE FROM Marks WHERE roll = 1", db)
    assert res7.success

    # 7. Check query history in Stack
    history = executor.history_stack.to_list()
    assert len(history) == 7
