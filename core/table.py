"""
MiniDB - Core Domain Layer
Module: table.py
Description: Table representation with DoublyLinkedList record storage, schema integrity, and index integration.
Educational Purpose: Demonstrates how real DBMS tables manage row storage in linked memory structures,
enforce primary key uniqueness, synchronize secondary indexes, and execute custom merge/quick sorts.
"""

from typing import Any, Callable, Dict, List, Optional
from core.schema import Schema
from core.record import Record
from dsa.linked_list import DoublyLinkedList
from dsa.sorting import merge_sort, quick_sort
from indexing.index_manager import IndexManager, IndexType


class Table:
    """Represents a database table in MiniDB."""

    def __init__(self, name: str, schema: Schema):
        self.name: str = name.strip()
        self.schema: Schema = schema
        # In-memory record storage powered by custom DoublyLinkedList
        self.records: DoublyLinkedList = DoublyLinkedList()
        # Index manager maintaining Hash & BST indexes
        self.index_manager: IndexManager = IndexManager(self.name)

        if not self.name:
            raise ValueError("Table name cannot be empty")

        # Automatically create a Hash Index on the Primary Key column if defined
        if self.schema.primary_key:
            self.index_manager.create_index(self.schema.primary_key, IndexType.HASH)

    def insert(self, raw_data: Dict[str, Any]) -> Record:
        """
        Validates schema, enforces primary key uniqueness, appends to linked list,
        and registers the new row into active indexes.
        """
        # 1. Validate and cast values
        validated_data = self.schema.validate_record(raw_data)

        # 2. Check Primary Key constraint
        pk_col = self.schema.primary_key
        if pk_col is not None:
            pk_val = validated_data.get(pk_col)
            if pk_val is None:
                raise ValueError(f"Primary key '{pk_col}' cannot be null")

            # Check for existing duplicate primary key
            if self.get_by_pk(pk_val) is not None:
                raise ValueError(f"Duplicate primary key value '{pk_val}' for column '{pk_col}'")

        # 3. Create Record instance and append to DoublyLinkedList
        new_record = Record(validated_data)
        self.records.append(new_record)

        # 4. Synchronize active indexes
        self.index_manager.on_record_inserted(new_record)

        return new_record

    def get_by_pk(self, pk_value: Any) -> Optional[Record]:
        """
        Fast lookup of record by primary key value.
        Uses Hash Index if active (O(1)), else scans linked list (O(N)).
        """
        pk_col = self.schema.primary_key
        if not pk_col:
            return None

        # Try index lookup first
        pk_idx = self.index_manager.get_index(pk_col)
        if pk_idx is not None:
            matches = pk_idx.search(pk_value)
            return matches[0] if matches else None

        # Fallback to linear scan across DoublyLinkedList
        for record in self.records:
            if record.get(pk_col) == pk_value:
                return record
        return None

    def select(
        self,
        columns: Optional[List[str]] = None,
        predicate: Optional[Callable[[Record], bool]] = None,
        order_by_col: Optional[str] = None,
        ascending: bool = True,
        sort_algo: str = "merge",
    ) -> List[Record]:
        """
        Retrieves records matching predicate, optionally sorted.
        Sort uses custom merge_sort or quick_sort.
        """
        # Collect candidate records
        matched_records: List[Record] = []
        for record in self.records:
            if predicate is None or predicate(record):
                matched_records.append(record)

        # Apply sorting if requested
        if order_by_col:
            if not self.schema.has_column(order_by_col):
                raise ValueError(f"Order by column '{order_by_col}' does not exist in table '{self.name}'")

            if sort_algo.lower() == "quick":
                sort_result = quick_sort(matched_records, key_extractor=order_by_col, ascending=ascending)
            else:
                sort_result = merge_sort(matched_records, key_extractor=order_by_col, ascending=ascending)

            matched_records = sort_result.sorted_items

        return matched_records

    def update(self, predicate: Callable[[Record], bool], update_values: Dict[str, Any]) -> int:
        """
        Updates matching records with new values.
        Validates schema, checks PK conflicts, and updates indexes.
        Returns count of updated records.
        """
        updated_count = 0
        pk_col = self.schema.primary_key

        # Identify target records first
        targets: List[Record] = [r for r in self.records if predicate(r)]

        for target in targets:
            old_dict = target.to_dict()
            merged_dict = dict(old_dict)
            merged_dict.update(update_values)

            # Validate against schema
            clean_dict = self.schema.validate_record(merged_dict)

            # If PK is changing, verify no collision
            if pk_col and pk_col in update_values:
                new_pk = clean_dict[pk_col]
                old_pk = old_dict[pk_col]
                if new_pk != old_pk and self.get_by_pk(new_pk) is not None:
                    raise ValueError(f"Cannot update: Duplicate primary key '{new_pk}' exists")

            # Create temporary record representing old state for index update
            old_record_copy = Record(old_dict, row_id=target.row_id)

            # Apply changes
            for col_name, val in clean_dict.items():
                target.set(col_name, val)

            # Update indexes
            self.index_manager.on_record_updated(old_record_copy, target)
            updated_count += 1

        return updated_count

    def delete(self, predicate: Callable[[Record], bool]) -> int:
        """
        Deletes matching records from the DoublyLinkedList and indexes.
        Returns count of deleted records.
        """
        deleted_count = 0
        current = self.records.head

        while current is not None:
            next_node = current.next
            record: Record = current.data
            if predicate(record):
                # Unlink from linked list
                self.records.remove_node(current)
                # Unlink from active indexes
                self.index_manager.on_record_deleted(record)
                deleted_count += 1
            current = next_node

        return deleted_count

    def count(self) -> int:
        """Returns the total number of records."""
        return len(self.records)

    def to_list(self) -> List[Record]:
        """Returns all records as a Python list."""
        return self.records.to_list()

    def to_dict(self) -> Dict[str, Any]:
        """Serializes table schema and records for JSON persistence."""
        return {
            "name": self.name,
            "schema": self.schema.to_dict(),
            "records": [r.to_dict() for r in self.records],
            "indexes": self.index_manager.list_indexes(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Table":
        """Reconstructs table, schema, records, and indexes from JSON dictionary."""
        schema = Schema.from_dict(data["schema"])
        table = cls(name=data["name"], schema=schema)

        # Restore records
        for rec_dict in data.get("records", []):
            rec = Record(rec_dict)
            table.records.append(rec)

        # Restore custom indexes
        for idx_info in data.get("indexes", []):
            col = idx_info["column"]
            itype = idx_info["type"]
            if not table.index_manager.has_index(col):
                table.index_manager.create_index(col, itype)

        # Rebuild all indexes with loaded records
        table.index_manager.rebuild_all(table.records.to_list())
        return table

    def __len__(self) -> int:
        return self.count()

    def __repr__(self) -> str:
        return f"Table('{self.name}', columns={len(self.schema.columns)}, records={self.count()})"
