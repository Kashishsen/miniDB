"""
MiniDB - Custom Data Structures
Module: queue.py
Description: Queue (FIFO - First In First Out) implementation from scratch.
Educational Purpose: Demonstrates front/rear pointer operations, enqueue/dequeue in O(1),
used in MiniDB for transactional operation logging and activity feed queue.
"""

from typing import Any, List, Optional


class QueueNode:
    """Node element for linked Queue implementation."""

    def __init__(self, data: Any, next_node: Optional["QueueNode"] = None):
        self.data: Any = data
        self.next: Optional["QueueNode"] = next_node


class Queue:
    """
    Custom Queue data structure following FIFO (First-In, First-Out) principle.
    Backed by head (front) and tail (rear) pointers for O(1) enqueue and dequeue operations.
    """

    def __init__(self, max_capacity: Optional[int] = None):
        self.front: Optional[QueueNode] = None
        self.rear: Optional[QueueNode] = None
        self._size: int = 0
        self.max_capacity: Optional[int] = max_capacity

    def is_empty(self) -> bool:
        """Returns True if the queue has no elements."""
        return self._size == 0

    def is_full(self) -> bool:
        """Returns True if the queue has reached max_capacity."""
        if self.max_capacity is None:
            return False
        return self._size >= self.max_capacity

    def __len__(self) -> int:
        """Returns the number of elements in the queue."""
        return self._size

    def enqueue(self, data: Any) -> None:
        """
        Inserts an element at the rear of the queue.
        Time Complexity: O(1)
        """
        if self.is_full():
            # Drop oldest from front if bounded buffer
            self.dequeue()

        new_node = QueueNode(data)
        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            if self.rear is not None:
                self.rear.next = new_node
            self.rear = new_node
        self._size += 1

    def dequeue(self) -> Any:
        """
        Removes and returns the element at the front of the queue.
        Time Complexity: O(1)
        """
        if self.is_empty():
            raise IndexError("dequeue from empty queue")

        removed_node = self.front
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._size -= 1
        return removed_node.data

    def peek(self) -> Optional[Any]:
        """
        Returns the front element without removing it.
        Time Complexity: O(1)
        """
        if self.is_empty():
            return None
        return self.front.data

    def clear(self) -> None:
        """Clears all elements from the queue."""
        self.front = None
        self.rear = None
        self._size = 0

    def to_list(self) -> List[Any]:
        """
        Returns elements from front to rear as a list.
        Front is at index 0.
        """
        items = []
        current = self.front
        while current is not None:
            items.append(current.data)
            current = current.next
        return items

    def __repr__(self) -> str:
        items = self.to_list()
        return f"Queue(front={items[:5]}..., size={self._size})"
