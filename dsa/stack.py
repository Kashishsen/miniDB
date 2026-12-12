"""
MiniDB - Custom Data Structures
Module: stack.py
Description: Stack (LIFO - Last In First Out) implementation from scratch.
Educational Purpose: Demonstrates stack pointer operations (push, pop, peek),
used in MiniDB for SQL Query History tracking, navigation, and operation rollback.
"""

from typing import Any, List, Optional


class StackNode:
    """Node element for linked Stack implementation."""

    def __init__(self, data: Any, next_node: Optional["StackNode"] = None):
        self.data: Any = data
        self.next: Optional["StackNode"] = next_node


class Stack:
    """
    Custom Stack data structure following LIFO (Last-In, First-Out) principle.
    Backed by a singly-linked chain of StackNodes for O(1) push, pop, and peek operations.
    """

    def __init__(self, max_capacity: Optional[int] = None):
        self.top: Optional[StackNode] = None
        self._size: int = 0
        self.max_capacity: Optional[int] = max_capacity

    def is_empty(self) -> bool:
        """Returns True if the stack has no items."""
        return self._size == 0

    def is_full(self) -> bool:
        """Returns True if a capacity limit is set and reached."""
        if self.max_capacity is None:
            return False
        return self._size >= self.max_capacity

    def __len__(self) -> int:
        """Returns the number of elements in the stack."""
        return self._size

    def push(self, data: Any) -> None:
        """
        Pushes an element onto the top of the stack.
        Time Complexity: O(1)
        """
        if self.is_full():
            # If bounded stack (e.g. max history limit), drop oldest by re-capping
            # or raise OverflowError based on mode. For history, we truncate bottom.
            self._remove_bottom()

        new_node = StackNode(data, next_node=self.top)
        self.top = new_node
        self._size += 1

    def pop(self) -> Any:
        """
        Pops and returns the element from the top of the stack.
        Time Complexity: O(1)
        """
        if self.is_empty():
            raise IndexError("pop from empty stack")

        popped_node = self.top
        self.top = self.top.next
        self._size -= 1
        return popped_node.data

    def peek(self) -> Optional[Any]:
        """
        Returns the top element without removing it.
        Time Complexity: O(1)
        """
        if self.is_empty():
            return None
        return self.top.data

    def _remove_bottom(self) -> None:
        """Internal helper to drop bottom element when max_capacity is reached."""
        if self.is_empty() or self._size == 1:
            self.top = None
            self._size = 0
            return

        current = self.top
        while current.next and current.next.next:
            current = current.next
        current.next = None
        self._size -= 1

    def clear(self) -> None:
        """Clears all elements from the stack."""
        self.top = None
        self._size = 0

    def to_list(self) -> List[Any]:
        """
        Returns elements from top to bottom as a list.
        Top is at index 0.
        """
        items = []
        current = self.top
        while current is not None:
            items.append(current.data)
            current = current.next
        return items

    def __repr__(self) -> str:
        items = self.to_list()
        return f"Stack(top={items[:5]}..., size={self._size})"
