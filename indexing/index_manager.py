"""
MiniDB - Indexing Layer
Module: index_manager.py
Description: Hash Index and BST Index implementations connected to MiniDB tables.
Educational Purpose: Demonstrates how secondary database indexes accelerate lookup times
from O(N) to O(1) using Hash Table and O(log N) using Binary Search Tree.
"""

from typing import Any, Dict, List, Optional
from dsa.hash_table import HashTable
from dsa.bst import BinarySearchTree


class IndexType:
    HASH = "HASH"
    BST = "BST"
    ALL_TYPES = [HASH, BST]


class BaseIndex:
    """Abstract base class for all table indexes in MiniDB."""

    def __init__(self, column_name: str, index_type: str):
        self.column_name: str = column_name
        self.index_type: str = index_type

    def add(self, key: Any, record: Any) -> None:
        raise NotImplementedError

    def remove(self, key: Any, record: Any) -> None:
        raise NotImplementedError

    def search(self, key: Any) -> List[Any]:
        raise NotImplementedError

    def clear(self) -> None:
        raise NotImplementedError

    def size(self) -> int:
        raise NotImplementedError


class HashIndex(BaseIndex):
    """
    Hash-based index backed by custom HashTable with Separate Chaining.
    Provides O(1) average lookup time for exact equality matches (=).
    """

    def __init__(self, column_name: str):
        super().__init__(column_name, IndexType.HASH)
        self.table: HashTable = HashTable()

    def add(self, key: Any, record: Any) -> None:
        if key is None:
            return
        # Retrieve existing list of records for this key or create new
        existing_records = self.table.get_or_default(key, None)
        if existing_records is None:
            self.table.put(key, [record])
        else:
            if record not in existing_records:
                existing_records.append(record)

    def remove(self, key: Any, record: Any) -> None:
        if key is None:
            return
        existing_records = self.table.get_or_default(key, None)
        if existing_records is not None:
            if record in existing_records:
                existing_records.remove(record)
            if len(existing_records) == 0:
                self.table.remove(key)

    def search(self, key: Any) -> List[Any]:
        """Looks up all records with the given key in O(1) average time."""
        records = self.table.get_or_default(key, None)
        return list(records) if records is not None else []

    def clear(self) -> None:
        self.table.clear()

    def size(self) -> int:
        return len(self.table)

    def get_stats(self) -> Dict[str, Any]:
        stats = self.table.get_stats()
        stats["index_type"] = self.index_type
        stats["column"] = self.column_name
        return stats


class BSTIndex(BaseIndex):
    """
    Binary Search Tree index backed by custom BinarySearchTree.
    Provides O(log N) lookup time and supports range scans (BETWEEN, <, >, <=, >=).
    """

    def __init__(self, column_name: str):
        super().__init__(column_name, IndexType.BST)
        self.bst: BinarySearchTree = BinarySearchTree()

    def add(self, key: Any, record: Any) -> None:
        if key is None:
            return
        self.bst.insert(key, record)

    def remove(self, key: Any, record: Any) -> None:
        if key is None:
            return
        self.bst.delete(key, record)

    def search(self, key: Any) -> List[Any]:
        """Looks up records by exact key in O(log N) average time."""
        results = self.bst.search(key)
        return list(results) if results is not None else []

    def range_search(self, min_key: Any, max_key: Any) -> List[Any]:
        """Returns all records where min_key <= column_value <= max_key."""
        return self.bst.range_search(min_key, max_key)

    def clear(self) -> None:
        self.bst.clear()

    def size(self) -> int:
        return len(self.bst)

    def get_stats(self) -> Dict[str, Any]:
        return {
            "index_type": self.index_type,
            "column": self.column_name,
            "size": len(self.bst),
            "tree_height": self.bst.height(),
        }


class IndexManager:
    """Manages all active indexes (Hash & BST) for a table."""

    def __init__(self, table_name: str):
        self.table_name: str = table_name
        # Maps column_name.lower() -> BaseIndex
        self._indexes: Dict[str, BaseIndex] = {}

    def create_index(self, column_name: str, index_type: str = IndexType.HASH) -> BaseIndex:
        """Creates and registers a new index on the given column."""
        col_key = column_name.lower()
        idx_type_upper = index_type.upper()

        if idx_type_upper == IndexType.HASH:
            index_obj = HashIndex(column_name)
        elif idx_type_upper == IndexType.BST:
            index_obj = BSTIndex(column_name)
        else:
            raise ValueError(f"Unknown index type '{index_type}'. Choose from {IndexType.ALL_TYPES}")

        self._indexes[col_key] = index_obj
        return index_obj

    def drop_index(self, column_name: str) -> bool:
        """Removes the index on the specified column."""
        col_key = column_name.lower()
        if col_key in self._indexes:
            del self._indexes[col_key]
            return True
        return False

    def get_index(self, column_name: str) -> Optional[BaseIndex]:
        """Returns the index for the given column if one exists."""
        return self._indexes.get(column_name.lower())

    def has_index(self, column_name: str) -> bool:
        return column_name.lower() in self._indexes

    def list_indexes(self) -> List[Dict[str, Any]]:
        """Returns metadata for all active indexes on this table."""
        result = []
        for col_lower, idx in self._indexes.items():
            result.append({
                "column": idx.column_name,
                "type": idx.index_type,
                "size": idx.size(),
            })
        return result

    def on_record_inserted(self, record: Any) -> None:
        """Updates all indexes with the newly inserted record."""
        for idx in self._indexes.values():
            key = record.get(idx.column_name)
            idx.add(key, record)

    def on_record_deleted(self, record: Any) -> None:
        """Removes record from all active indexes."""
        for idx in self._indexes.values():
            key = record.get(idx.column_name)
            idx.remove(key, record)

    def on_record_updated(self, old_record: Any, new_record: Any) -> None:
        """Synchronizes indexes when record columns are updated."""
        for idx in self._indexes.values():
            old_key = old_record.get(idx.column_name)
            new_key = new_record.get(idx.column_name)
            if old_key != new_key:
                idx.remove(old_key, old_record)
                idx.add(new_key, new_record)

    def rebuild_all(self, records: List[Any]) -> None:
        """Rebuilds all indexes from scratch from the current list of records."""
        for idx in self._indexes.values():
            idx.clear()
            for record in records:
                key = record.get(idx.column_name)
                idx.add(key, record)
