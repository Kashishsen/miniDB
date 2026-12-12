# MiniDB — Mini Database Management System

> **Academic Project:** Bachelor of Computer Applications (BCA) — 2nd Year  
> **Course:** Data Structures & Algorithms / Database Management Systems  
> **Platform:** Windows Desktop Application  
> **GUI Framework:** CustomTkinter (Modern Dark Navy Theme)  
> **Persistence:** Local JSON Filesystem  

---

## 1. Project Overview

**MiniDB** is a lightweight, educational desktop Database Management System (DBMS). Unlike traditional academic database projects that merely wrap SQLite or MySQL, **MiniDB contains no external database engines**. Every core database operation—from row storage and indexing to searching, sorting, and query execution—is implemented from scratch using fundamental **Data Structures and Algorithms (DSA)** in pure Python.

---

## 2. System Architecture

```text
+--------------------------------------------------------------+
|                   CustomTkinter Desktop GUI                  |
| (Dashboard, Databases, Tables, Query Editor, Search, Indexes)|
+------------------------------+-------------------------------+
                               |
+------------------------------v-------------------------------+
|                 Application Controller Layer                 |
|             (AppController, State, Event Dispatch)           |
+------------------------------+-------------------------------+
                               |
+------------------------------v-------------------------------+
|               SQL Query Engine & Indexing Layer              |
|   (QueryParser, Validator, QueryExecutor, Hash & BST Index)  |
+------------------------------+-------------------------------+
                               |
+------------------------------v-------------------------------+
|                    Core Domain Logic Layer                   |
|           (Database, Table, Schema, Column, Record)          |
+------------------------------+-------------------------------+
                               |
+------------------------------v-------------------------------+
|                 Custom Pure Python DSA Layer                 |
| (LinkedList, Stack, Queue, HashTable, BST, Sorting, Searching)|
+------------------------------+-------------------------------+
                               |
+------------------------------v-------------------------------+
|                     Storage & Persistence                    |
|             (FileManager, Serialization, JSON files)         |
+------------------------------+-------------------------------+
                               |
+------------------------------v-------------------------------+
|                       JSON Files on Disk                     |
|                  data/databases/<DatabaseName>/              |
+--------------------------------------------------------------+
```

---

## 3. Data Structures & Algorithms (DSA) Integration

Every data structure and algorithm is built from scratch and directly powers a functional component in MiniDB:

| Custom Implementation | File Location | Academic Role in MiniDB | Complexity |
| :--- | :--- | :--- | :--- |
| **Doubly Linked List** | `dsa/linked_list.py` | In-memory row management, fast node insertion & deletion | Append: $O(1)$, Remove: $O(1)$ |
| **Stack** | `dsa/stack.py` | SQL query execution history (LIFO recall & undo) | Push/Pop: $O(1)$ |
| **Queue** | `dsa/queue.py` | Transaction logging & live dashboard operation feed (FIFO) | Enqueue/Dequeue: $O(1)$ |
| **Hash Table** | `dsa/hash_table.py` | **Hash Index** for exact equality matches & PK uniqueness | Average: $O(1)$, Resizing: $>0.75$ |
| **Binary Search Tree** | `dsa/bst.py` | **BST Index** for ordered lookups and range scans | Search: $O(\log N)$, Range: $O(K + \log N)$ |
| **Linear Search** | `dsa/searching.py` | Sequential row scanning across unindexed columns | $O(N)$ comparisons |
| **Binary Search** | `dsa/searching.py` | Divide-and-conquer search on pre-sorted columns | $O(\log N)$ comparisons |
| **Merge Sort** | `dsa/sorting.py` | Stable divide-and-conquer sorting for `ORDER BY` queries | $O(N \log N)$ guaranteed |
| **Quick Sort** | `dsa/sorting.py` | In-place partition sorting for table view grids | $O(N \log N)$ average |

---

## 4. Supported SQL Syntax

MiniDB features an SQL-like query parser and executor supporting:

```sql
-- 1. Create a Table with typed columns and Primary Key
CREATE TABLE Students (student_id INT PRIMARY KEY, name STRING, age INT, gpa FLOAT, is_active BOOLEAN);

-- 2. Insert Records (with automatic schema type casting & PK uniqueness check)
INSERT INTO Students (student_id, name, age, gpa, is_active) VALUES (101, 'Aarav Sharma', 20, 3.85, True);
INSERT INTO Students VALUES (102, 'Diya Patel', 21, 3.92, True);

-- 3. Select with Projection, WHERE Condition, and ORDER BY
SELECT name, gpa FROM Students WHERE gpa > 3.5 ORDER BY gpa DESC;

-- 4. Create Secondary Indexes (Hash or BST)
CREATE INDEX ON Students (name) USING HASH;
CREATE INDEX ON Students (gpa) USING BST;

-- 5. Update Record
UPDATE Students SET gpa = 4.0 WHERE student_id = 101;

-- 6. Delete Record
DELETE FROM Students WHERE student_id = 102;

-- 7. Drop Table
DROP TABLE Students;
```

---

## 5. 3-Member Team Division Breakdown

The project architecture is cleanly divided into three distinct modules for independent presentation during academic assessment:

### Member 1: Database Architecture & Persistent Storage
- Database, Table, Column, Schema, and Record domain models (`core/`).
- Schema validation, type casting (INT, FLOAT, STRING, BOOLEAN), and Primary Key uniqueness.
- Safe JSON storage layer with atomic file writes (`storage/`).
- Custom `DoublyLinkedList` for in-memory record storage.
- Custom `Stack` (query history) and `Queue` (transaction operations feed).

### Member 2: Data Structures, Algorithms & Query Engine
- Custom Separate-Chaining `HashTable` with polynomial rolling hash and dynamic resizing.
- Custom `BinarySearchTree` supporting node deletion (3 cases) and range search.
- Custom `LinearSearch`, `BinarySearch`, `MergeSort` (stable), and `QuickSort`.
- SQL Lexer, Parser, Condition Evaluator (`=, !=, <, <=, >, >=, LIKE, AND, OR`), and Validator.
- Query Executor with automatic index-acceleration routing.
- Performance Analyzer benchmarking 100, 1k, 10k, and 50k records.

### Member 3: Desktop GUI, User Experience & Integration
- Modern CustomTkinter desktop interface (dark navy `#0A0E1A` with indigo & violet accents).
- Sidebar navigation across 9 views:
  1. **Dashboard:** KPI stat cards, live activity queue feed, query history stack.
  2. **Databases:** Create, open, close, and delete databases.
  3. **Tables:** Schema viewer, record CRUD, dynamic sort toolbar.
  4. **Query Editor:** Multi-line editor, syntax templates, execution timer, result grid.
  5. **Search:** Algorithm comparison playground (Linear vs Binary vs Hash vs BST).
  6. **Indexes:** Manage Hash and BST indexes with diagnostic metrics.
  7. **Performance:** Multi-scale benchmark runner with Tkinter Canvas graphical bar charts.
  8. **Settings:** Storage inspector, theme switcher, sample dataset generator.
  9. **About:** Architecture overview and Viva defense notes.
- Pytest test suite and PyInstaller packaging (`MiniDB.exe`).

---

## 6. How to Run the Application

### Prerequisites
- Python 3.10+ (tested on Python 3.14)
- Dependencies: `customtkinter`, `pytest`, `pyinstaller`

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run Desktop GUI Application
python main.py

# 3. (Optional) Run in Command-Line Interface (CLI) mode
python main.py --cli
```

---

## 7. Running the Automated Test Suite

MiniDB includes a unit and integration test suite using `pytest`:

```bash
python -m pytest -v
```

Tests cover:
- Doubly Linked List, Stack, Queue operations
- Hash Table collision handling, separate chaining, and resizing
- BST insertion, search, 3 deletion cases, and range queries
- Linear search, Binary search, Merge sort, and Quick sort
- Table CRUD, Schema validation, Primary Key constraint violation prevention
- Atomic JSON persistence and re-loading
- SQL Parser, Condition evaluator, Query Executor, and Index acceleration
- Performance benchmark runner

---

## 8. Viva Voce Defense Guide (Q&A)

### Q1. Why did you use a Doubly Linked List for table records?
**Ans:** A Doubly Linked List allows $O(1)$ row insertion (appending/prepending) and $O(1)$ node removal when the node reference is held during deletion. It dynamically scales row memory without needing large contiguous memory reallocation.

### Q2. Why does your Hash Table use Separate Chaining instead of Open Addressing?
**Ans:** In database indexing, non-unique secondary columns frequently map identical values to the same bucket. Separate Chaining resolves collisions by chaining nodes in a linked list per bucket, preventing primary clustering and simplifying deletion.

### Q3. What is the difference between the Hash Index and BST Index in MiniDB?
**Ans:** 
- **Hash Index ($O(1)$):** Computes polynomial rolling hash for constant-time exact equality matches (`WHERE id = 101`). It cannot evaluate ranges or order.
- **BST Index ($O(\log N)$):** Keeps keys sorted in a binary search tree. It supports ordered scans and range queries (`WHERE gpa BETWEEN 3.5 AND 4.0`).

### Q4. Why is Merge Sort preferred for database query results?
**Ans:** Merge Sort is a stable sorting algorithm with guaranteed $O(N \log N)$ worst-case time complexity. In relational databases, stability ensures that previously ordered columns retain their relative positions when sorted on secondary attributes.

### Q5. How does MiniDB protect against data loss during saves?
**Ans:** File writes are atomic: records are serialized and saved to a `.tmp` file first. Once complete, the `.tmp` file atomically replaces the target `<TableName>.json` file, preventing file corruption if the application abruptly terminates.
