"""
MiniDB - Custom Data Structures
Module: linked_list.py
Description: Doubly Linked List implementation for in-memory record storage.
Educational Purpose: Demonstrates node pointer manipulation, bidirectional traversal,
and dynamic memory management without using built-in list primitives for storage.
"""

from typing import Any, Optional, Iterator, List, Callable


class Node:
    """Represents an individual node in the doubly linked list."""

    def __init__(self, data: Any, prev_node: Optional["Node"] = None, next_node: Optional["Node"] = None):
        self.data: Any = data
        self.prev: Optional["Node"] = prev_node
        self.next: Optional["Node"] = next_node

    def __repr__(self) -> str:
        return f"Node({self.data})"


class DoublyLinkedList:
    """
    Doubly Linked List data structure used to maintain table records in MiniDB.
    Supports O(1) appending and prepending, and O(N) arbitrary index operations.
    """

    def __init__(self):
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self._size: int = 0

    def is_empty(self) -> bool:
        """Checks if the linked list is empty."""
        return self._size == 0

    def __len__(self) -> int:
        """Returns the number of elements in the list."""
        return self._size

    def append(self, data: Any) -> Node:
        """
        Inserts an element at the end of the list.
        Time Complexity: O(1)
        """
        new_node = Node(data)
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            if self.tail is not None:
                self.tail.next = new_node
            self.tail = new_node
        self._size += 1
        return new_node

    def prepend(self, data: Any) -> Node:
        """
        Inserts an element at the beginning of the list.
        Time Complexity: O(1)
        """
        new_node = Node(data)
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            if self.head is not None:
                self.head.prev = new_node
            self.head = new_node
        self._size += 1
        return new_node

    def insert_at(self, index: int, data: Any) -> Node:
        """
        Inserts an element at the specified 0-based index.
        Time Complexity: O(N)
        """
        if index < 0 or index > self._size:
            raise IndexError(f"Index {index} out of bounds for list of size {self._size}")

        if index == 0:
            return self.prepend(data)
        if index == self._size:
            return self.append(data)

        # Traverse to the target index
        current = self._get_node(index)
        new_node = Node(data, prev_node=current.prev, next_node=current)
        if current.prev is not None:
            current.prev.next = new_node
        current.prev = new_node
        self._size += 1
        return new_node

    def _get_node(self, index: int) -> Node:
        """Helper to retrieve node at index using bidirectional search optimization."""
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of bounds (size={self._size})")

        # Optimize: traverse from head if closer to start, else from tail
        if index < self._size // 2:
            current = self.head
            for _ in range(index):
                current = current.next
        else:
            current = self.tail
            for _ in range(self._size - 1 - index):
                current = current.prev
        return current

    def get(self, index: int) -> Any:
        """Retrieves data at the specified 0-based index."""
        return self._get_node(index).data

    def set_at(self, index: int, data: Any) -> None:
        """Updates data at the specified 0-based index."""
        node = self._get_node(index)
        node.data = data

    def delete_at(self, index: int) -> Any:
        """
        Removes and returns data at the specified index.
        Time Complexity: O(N)
        """
        if self.is_empty():
            raise IndexError("Cannot delete from an empty list")
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of bounds (size={self._size})")

        node_to_delete = self._get_node(index)
        return self.remove_node(node_to_delete)

    def remove_node(self, node: Node) -> Any:
        """
        Unlinks an existing node in O(1) time if node reference is known.
        Time Complexity: O(1)
        """
        if node is None:
            return None

        # Update neighboring links
        if node.prev is not None:
            node.prev.next = node.next
        else:
            # Node was head
            self.head = node.next

        if node.next is not None:
            node.next.prev = node.prev
        else:
            # Node was tail
            self.tail = node.prev

        self._size -= 1
        data = node.data
        node.prev = None
        node.next = None
        return data

    def remove_if(self, predicate: Callable[[Any], bool]) -> int:
        """
        Removes all nodes where predicate(node.data) is True.
        Returns count of removed items.
        """
        count = 0
        current = self.head
        while current is not None:
            next_node = current.next
            if predicate(current.data):
                self.remove_node(current)
                count += 1
            current = next_node
        return count

    def find_first(self, predicate: Callable[[Any], bool]) -> Optional[Any]:
        """Finds and returns the first element satisfying predicate."""
        for item in self:
            if predicate(item):
                return item
        return None

    def find_all(self, predicate: Callable[[Any], bool]) -> List[Any]:
        """Finds and returns all elements satisfying predicate."""
        results = []
        for item in self:
            if predicate(item):
                results.append(item)
        return results

    def clear(self) -> None:
        """Empties the linked list."""
        self.head = None
        self.tail = None
        self._size = 0

    def to_list(self) -> List[Any]:
        """Converts the linked list into a standard Python list."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def from_list(self, items: List[Any]) -> None:
        """Populates the linked list from an iterable list."""
        self.clear()
        for item in items:
            self.append(item)

    def __iter__(self) -> Iterator[Any]:
        """Enables Pythonic iteration: for item in linked_list: ..."""
        current = self.head
        while current is not None:
            yield current.data
            current = current.next

    def __repr__(self) -> str:
        items = [repr(x) for x in self]
        return f"DoublyLinkedList([{' <-> '.join(items)}])"
