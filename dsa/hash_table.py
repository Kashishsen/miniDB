"""
MiniDB - Custom Data Structures
Module: hash_table.py
Description: Hash Table implemented with Separate Chaining for collision resolution.
Educational Purpose: Pure DSA implementation demonstrating custom hash computation,
bucket array manipulation, collision resolution via linked chains, and dynamic resizing.
Crucial: Does NOT use Python's built-in dict for the indexing engine.
"""

from typing import Any, List, Optional, Tuple


class HashEntry:
    """Represents a key-value node within a bucket chain."""

    def __init__(self, key: Any, value: Any, next_entry: Optional["HashEntry"] = None):
        self.key: Any = key
        self.value: Any = value
        self.next: Optional["HashEntry"] = next_entry

    def __repr__(self) -> str:
        return f"HashEntry({self.key}: {self.value})"


class HashTable:
    """
    Custom Hash Table utilizing Separate Chaining for collision resolution.
    Powers MiniDB's Hash Index for O(1) average-time record lookups.
    """

    INITIAL_CAPACITY = 31  # Prime capacity reduces initial clustering
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity: int = INITIAL_CAPACITY):
        self._capacity: int = capacity
        # Bucket array of fixed size containing chain head pointers
        self._buckets: List[Optional[HashEntry]] = [None] * self._capacity
        self._size: int = 0
        self._collision_count: int = 0

    def _hash(self, key: Any) -> int:
        """
        Custom polynomial rolling hash function.
        Calculates an integer index within [0, capacity - 1].
        """
        # Convert any key into a standardized string representation
        key_str = str(key)
        hash_val = 0
        prime = 31

        for char in key_str:
            hash_val = (hash_val * prime + ord(char)) & 0xFFFFFFFF

        return hash_val % self._capacity

    def put(self, key: Any, value: Any) -> None:
        """
        Inserts or updates a key-value pair in the hash table.
        Time Complexity: Average O(1), Worst O(N) during high collision.
        """
        index = self._hash(key)
        current = self._buckets[index]

        # Check if key already exists in the chain; update if found
        while current is not None:
            if current.key == key:
                current.value = value
                return
            current = current.next

        # Key does not exist: prepend new entry at the bucket head
        if self._buckets[index] is not None:
            self._collision_count += 1

        new_entry = HashEntry(key, value, next_entry=self._buckets[index])
        self._buckets[index] = new_entry
        self._size += 1

        # Check load factor and resize if threshold is exceeded
        if self.load_factor() > self.MAX_LOAD_FACTOR:
            self._resize(self._capacity * 2 + 1)  # Grow to next odd/prime-like capacity

    def get(self, key: Any) -> Any:
        """
        Retrieves the value associated with key.
        Raises KeyError if key is not found.
        """
        index = self._hash(key)
        current = self._buckets[index]

        while current is not None:
            if current.key == key:
                return current.value
            current = current.next

        raise KeyError(f"Key '{key}' not found in HashTable")

    def get_or_default(self, key: Any, default: Any = None) -> Any:
        """Safe retrieval returning default if key does not exist."""
        try:
            return self.get(key)
        except KeyError:
            return default

    def contains(self, key: Any) -> bool:
        """Checks whether the given key exists in the table."""
        index = self._hash(key)
        current = self._buckets[index]
        while current is not None:
            if current.key == key:
                return True
            current = current.next
        return False

    def remove(self, key: Any) -> Any:
        """
        Removes the key-value pair from the table.
        Returns the removed value or raises KeyError.
        """
        index = self._hash(key)
        current = self._buckets[index]
        prev: Optional[HashEntry] = None

        while current is not None:
            if current.key == key:
                if prev is None:
                    # Removing the head of the chain
                    self._buckets[index] = current.next
                else:
                    prev.next = current.next

                self._size -= 1
                return current.value

            prev = current
            current = current.next

        raise KeyError(f"Cannot remove: Key '{key}' not found in HashTable")

    def _resize(self, new_capacity: int) -> None:
        """
        Rehashes all existing entries into a newly allocated larger bucket array.
        Maintains low load factor and O(1) performance as entries grow.
        """
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [None] * self._capacity
        self._size = 0
        self._collision_count = 0

        # Re-insert all active entries into the new buckets
        for entry in old_buckets:
            current = entry
            while current is not None:
                self.put(current.key, current.value)
                current = current.next

    def load_factor(self) -> float:
        """Returns the current load factor (size / capacity)."""
        return self._size / self._capacity if self._capacity > 0 else 0.0

    def keys(self) -> List[Any]:
        """Returns a list of all stored keys."""
        all_keys = []
        for bucket in self._buckets:
            curr = bucket
            while curr is not None:
                all_keys.append(curr.key)
                curr = curr.next
        return all_keys

    def values(self) -> List[Any]:
        """Returns a list of all stored values."""
        all_values = []
        for bucket in self._buckets:
            curr = bucket
            while curr is not None:
                all_values.append(curr.value)
                curr = curr.next
        return all_values

    def items(self) -> List[Tuple[Any, Any]]:
        """Returns a list of all (key, value) pairs."""
        all_items = []
        for bucket in self._buckets:
            curr = bucket
            while curr is not None:
                all_items.append((curr.key, curr.value))
                curr = curr.next
        return all_items

    def clear(self) -> None:
        """Resets the hash table to its initial empty state."""
        self._capacity = self.INITIAL_CAPACITY
        self._buckets = [None] * self._capacity
        self._size = 0
        self._collision_count = 0

    def get_stats(self) -> dict:
        """Returns statistical diagnostics for viva and performance inspection."""
        used_buckets = sum(1 for b in self._buckets if b is not None)
        max_chain_len = 0
        for b in self._buckets:
            curr = b
            length = 0
            while curr is not None:
                length += 1
                curr = curr.next
            if length > max_chain_len:
                max_chain_len = length

        return {
            "size": self._size,
            "capacity": self._capacity,
            "load_factor": round(self.load_factor(), 4),
            "used_buckets": used_buckets,
            "empty_buckets": self._capacity - used_buckets,
            "collision_count": self._collision_count,
            "max_chain_length": max_chain_len,
        }

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Any) -> bool:
        return self.contains(key)

    def __getitem__(self, key: Any) -> Any:
        return self.get(key)

    def __setitem__(self, key: Any, value: Any) -> None:
        self.put(key, value)

    def __delitem__(self, key: Any) -> None:
        self.remove(key)

    def __repr__(self) -> str:
        return f"HashTable(size={self._size}, capacity={self._capacity}, load_factor={self.load_factor():.2f})"
