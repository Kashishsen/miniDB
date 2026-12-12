"""
MiniDB - Custom Data Structures & Algorithms Package
Exports:
- DoublyLinkedList, Node
- Stack
- Queue
- HashTable, HashEntry
- BinarySearchTree, BSTNode
- linear_search, binary_search, SearchResult
- merge_sort, quick_sort, SortResult
"""

from dsa.linked_list import DoublyLinkedList, Node
from dsa.stack import Stack
from dsa.queue import Queue
from dsa.hash_table import HashTable, HashEntry
from dsa.bst import BinarySearchTree, BSTNode
from dsa.searching import linear_search, binary_search, SearchResult
from dsa.sorting import merge_sort, quick_sort, SortResult

__all__ = [
    "DoublyLinkedList",
    "Node",
    "Stack",
    "Queue",
    "HashTable",
    "HashEntry",
    "BinarySearchTree",
    "BSTNode",
    "linear_search",
    "binary_search",
    "SearchResult",
    "merge_sort",
    "quick_sort",
    "SortResult",
]
