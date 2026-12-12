"""
Tests for Custom Data Structures & Algorithms
Covers: DoublyLinkedList, Stack, Queue, HashTable, BinarySearchTree, Searching, Sorting.
"""

import pytest
from dsa.linked_list import DoublyLinkedList
from dsa.stack import Stack
from dsa.queue import Queue
from dsa.hash_table import HashTable
from dsa.bst import BinarySearchTree
from dsa.searching import linear_search, binary_search
from dsa.sorting import merge_sort, quick_sort


# =====================================================================
# 1. Doubly Linked List Tests
# =====================================================================

def test_linked_list_basic_operations():
    ll = DoublyLinkedList()
    assert ll.is_empty()
    assert len(ll) == 0

    ll.append(10)
    ll.append(20)
    ll.prepend(5)
    # List: 5 <-> 10 <-> 20
    assert len(ll) == 3
    assert ll.to_list() == [5, 10, 20]
    assert ll.get(0) == 5
    assert ll.get(1) == 10
    assert ll.get(2) == 20

    ll.insert_at(1, 7)
    # List: 5 <-> 7 <-> 10 <-> 20
    assert ll.to_list() == [5, 7, 10, 20]

    deleted = ll.delete_at(2)
    assert deleted == 10
    assert ll.to_list() == [5, 7, 20]

    ll.clear()
    assert ll.is_empty()
    assert len(ll) == 0


def test_linked_list_search_and_filter():
    ll = DoublyLinkedList()
    ll.from_list([{"id": 1, "name": "A"}, {"id": 2, "name": "B"}, {"id": 3, "name": "C"}])

    found = ll.find_first(lambda r: r["id"] == 2)
    assert found is not None
    assert found["name"] == "B"

    removed_count = ll.remove_if(lambda r: r["id"] > 1)
    assert removed_count == 2
    assert len(ll) == 1
    assert ll.get(0)["name"] == "A"


# =====================================================================
# 2. Stack Tests
# =====================================================================

def test_stack_lifo():
    stack = Stack()
    assert stack.is_empty()

    stack.push("Query 1")
    stack.push("Query 2")
    stack.push("Query 3")

    assert len(stack) == 3
    assert stack.peek() == "Query 3"
    assert stack.pop() == "Query 3"
    assert stack.pop() == "Query 2"
    assert len(stack) == 1
    assert stack.pop() == "Query 1"
    assert stack.is_empty()

    with pytest.raises(IndexError):
        stack.pop()


def test_stack_capacity_truncation():
    stack = Stack(max_capacity=3)
    stack.push("A")
    stack.push("B")
    stack.push("C")
    stack.push("D")  # Should drop oldest "A"

    items = stack.to_list()
    assert len(items) == 3
    assert items == ["D", "C", "B"]


# =====================================================================
# 3. Queue Tests
# =====================================================================

def test_queue_fifo():
    q = Queue()
    assert q.is_empty()

    q.enqueue("Op 1")
    q.enqueue("Op 2")
    q.enqueue("Op 3")

    assert len(q) == 3
    assert q.peek() == "Op 1"
    assert q.dequeue() == "Op 1"
    assert q.dequeue() == "Op 2"
    assert q.dequeue() == "Op 3"
    assert q.is_empty()

    with pytest.raises(IndexError):
        q.dequeue()


# =====================================================================
# 4. Hash Table with Separate Chaining Tests
# =====================================================================

def test_hash_table_crud_and_collision():
    ht = HashTable(capacity=7)  # Small capacity to induce collision and testing separate chaining
    ht.put("student_1", 95)
    ht.put("student_2", 88)
    ht.put("student_3", 72)
    ht.put("student_4", 91)

    assert len(ht) == 4
    assert ht.get("student_1") == 95
    assert ht.get("student_2") == 88
    assert ht.contains("student_3")
    assert not ht.contains("non_existent")

    # Update existing
    ht.put("student_1", 99)
    assert ht.get("student_1") == 99
    assert len(ht) == 4

    # Remove
    val = ht.remove("student_2")
    assert val == 88
    assert not ht.contains("student_2")
    assert len(ht) == 3

    # Dynamic resize verification
    for i in range(10, 50):
        ht.put(f"key_{i}", i)
    assert len(ht) == 43
    assert ht.load_factor() <= ht.MAX_LOAD_FACTOR


# =====================================================================
# 5. Binary Search Tree Tests
# =====================================================================

def test_bst_insert_search_inorder():
    bst = BinarySearchTree()
    assert bst.is_empty()

    # Insert keys
    for k in [50, 30, 70, 20, 40, 60, 80]:
        bst.insert(k, f"val_{k}")

    assert len(bst) == 7
    assert bst.contains(40)
    assert not bst.contains(999)
    assert bst.search_first(70) == "val_70"

    # Inorder traversal produces ascending sorted keys
    inorder = bst.inorder_traversal()
    keys = [item[0] for item in inorder]
    assert keys == [20, 30, 40, 50, 60, 70, 80]

    # Min and Max
    assert bst.min_node().key == 20
    assert bst.max_node().key == 80


def test_bst_deletion_cases():
    bst = BinarySearchTree()
    for k in [50, 30, 70, 20, 40, 60, 80]:
        bst.insert(k, k)

    # Case 1: Delete leaf (20)
    assert bst.delete(20)
    assert not bst.contains(20)

    # Case 2: Delete node with 1 child (30 now has only 40)
    assert bst.delete(30)
    assert not bst.contains(30)
    assert bst.contains(40)

    # Case 3: Delete node with 2 children (root 50)
    assert bst.delete(50)
    assert not bst.contains(50)
    # Remaining in order: 40, 60, 70, 80
    keys = [item[0] for item in bst.inorder_traversal()]
    assert keys == [40, 60, 70, 80]


def test_bst_range_search():
    bst = BinarySearchTree()
    for k in [10, 25, 30, 45, 50, 65, 80]:
        bst.insert(k, f"record_{k}")

    # Range [25, 50]
    results = bst.range_search(25, 50)
    assert "record_25" in results
    assert "record_30" in results
    assert "record_45" in results
    assert "record_50" in results
    assert "record_10" not in results
    assert "record_80" not in results


# =====================================================================
# 6. Searching Algorithms Tests
# =====================================================================

def test_linear_and_binary_search():
    records = [{"id": 1, "score": 80}, {"id": 3, "score": 90}, {"id": 5, "score": 95}, {"id": 7, "score": 85}]

    # Linear Search
    lin_res = linear_search(records, "id", 5)
    assert lin_res.found
    assert lin_res.matches[0]["score"] == 95
    assert lin_res.comparisons > 0

    # Binary Search on sorted list
    bin_res = binary_search(records, "id", 5)
    assert bin_res.found
    assert bin_res.matches[0]["score"] == 95
    assert bin_res.comparisons > 0

    # Search non-existent
    not_found = binary_search(records, "id", 99)
    assert not not_found.found


# =====================================================================
# 7. Sorting Algorithms Tests
# =====================================================================

def test_merge_and_quick_sort():
    data = [{"val": 42}, {"val": 12}, {"val": 88}, {"val": 3}, {"val": 55}]

    # Merge Sort Ascending
    m_asc = merge_sort(data, key_extractor="val", ascending=True)
    assert [x["val"] for x in m_asc.sorted_items] == [3, 12, 42, 55, 88]

    # Merge Sort Descending
    m_desc = merge_sort(data, key_extractor="val", ascending=False)
    assert [x["val"] for x in m_desc.sorted_items] == [88, 55, 42, 12, 3]

    # Quick Sort Ascending
    q_asc = quick_sort(data, key_extractor="val", ascending=True)
    assert [x["val"] for x in q_asc.sorted_items] == [3, 12, 42, 55, 88]

    # Quick Sort Descending
    q_desc = quick_sort(data, key_extractor="val", ascending=False)
    assert [x["val"] for x in q_desc.sorted_items] == [88, 55, 42, 12, 3]
