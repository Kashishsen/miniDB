"""
MiniDB - Custom Data Structures
Module: bst.py
Description: Binary Search Tree (BST) implementation supporting ordered indexing.
Educational Purpose: Demonstrates recursive and iterative tree algorithms:
in-order traversal, tree search, minimum/maximum lookup, node deletion with 3 cases,
and range queries for SQL indexing without using external libraries.
"""

from typing import Any, List, Optional, Tuple


class BSTNode:
    """Represents a node in the Binary Search Tree."""

    def __init__(self, key: Any, value: Any):
        self.key: Any = key
        # Values stored as a list to support non-unique secondary indexes gracefully
        self.values: List[Any] = [value]
        self.left: Optional["BSTNode"] = None
        self.right: Optional["BSTNode"] = None

    def add_value(self, value: Any) -> None:
        """Appends a new value to the list of records matching this key."""
        self.values.append(value)

    def remove_value(self, value: Any) -> bool:
        """Removes a specific value. Returns True if list becomes empty."""
        if value in self.values:
            self.values.remove(value)
        return len(self.values) == 0

    def __repr__(self) -> str:
        return f"BSTNode(key={self.key}, count={len(self.values)})"


class BinarySearchTree:
    """
    Custom Binary Search Tree for ordered and range indexing in MiniDB.
    Maintains keys in sorted order: left < current <= right.
    """

    def __init__(self):
        self.root: Optional[BSTNode] = None
        self._size: int = 0  # Count of distinct keys

    def is_empty(self) -> bool:
        """Returns True if the tree contains no nodes."""
        return self.root is None

    def __len__(self) -> int:
        """Returns count of distinct keys in the tree."""
        return self._size

    def insert(self, key: Any, value: Any) -> None:
        """
        Inserts a key-value pair into the BST.
        If key already exists, value is appended to node's value list.
        Time Complexity: Average O(log N), Worst O(N) if unbalanced.
        """
        if self.root is None:
            self.root = BSTNode(key, value)
            self._size += 1
            return

        current = self.root
        while True:
            if key == current.key:
                # Key already exists: append value
                current.add_value(value)
                return
            elif key < current.key:
                if current.left is None:
                    current.left = BSTNode(key, value)
                    self._size += 1
                    return
                current = current.left
            else:
                if current.right is None:
                    current.right = BSTNode(key, value)
                    self._size += 1
                    return
                current = current.right

    def search(self, key: Any) -> Optional[List[Any]]:
        """
        Searches for a key in the BST.
        Returns list of matching values or None if key is absent.
        Time Complexity: Average O(log N), Worst O(N).
        """
        current = self.root
        while current is not None:
            if key == current.key:
                return current.values
            elif key < current.key:
                current = current.left
            else:
                current = current.right
        return None

    def search_first(self, key: Any) -> Optional[Any]:
        """Convenience method returning the first value associated with key."""
        vals = self.search(key)
        return vals[0] if vals else None

    def contains(self, key: Any) -> bool:
        """Returns True if key is found in the BST."""
        return self.search(key) is not None

    def min_node(self, subtree_root: Optional[BSTNode] = None) -> Optional[BSTNode]:
        """
        Finds the node with the minimum key in a subtree (leftmost node).
        """
        current = subtree_root or self.root
        if current is None:
            return None
        while current.left is not None:
            current = current.left
        return current

    def max_node(self, subtree_root: Optional[BSTNode] = None) -> Optional[BSTNode]:
        """
        Finds the node with the maximum key in a subtree (rightmost node).
        """
        current = subtree_root or self.root
        if current is None:
            return None
        while current.right is not None:
            current = current.right
        return current

    def delete(self, key: Any, value: Optional[Any] = None) -> bool:
        """
        Deletes a key (or a specific value under the key) from the BST.
        Handles the 3 standard BST deletion cases:
        1. Leaf node
        2. Node with 1 child
        3. Node with 2 children (replaced by in-order successor)
        Returns True if deletion was successful.
        """
        # If value is specified and key has multiple values, just remove value
        if value is not None:
            node = self._find_node(key)
            if node and len(node.values) > 1:
                node.remove_value(value)
                return True

        # Perform full node removal
        deleted_flag = [False]
        self.root = self._delete_recursive(self.root, key, deleted_flag)
        if deleted_flag[0]:
            self._size -= 1
        return deleted_flag[0]

    def _find_node(self, key: Any) -> Optional[BSTNode]:
        """Helper to locate node by key."""
        current = self.root
        while current is not None:
            if key == current.key:
                return current
            elif key < current.key:
                current = current.left
            else:
                current = current.right
        return None

    def _delete_recursive(self, current: Optional[BSTNode], key: Any, flag: List[bool]) -> Optional[BSTNode]:
        """Recursive helper implementing 3 deletion cases."""
        if current is None:
            return None

        if key < current.key:
            current.left = self._delete_recursive(current.left, key, flag)
            return current
        elif key > current.key:
            current.right = self._delete_recursive(current.right, key, flag)
            return current
        else:
            # Found the node to delete
            flag[0] = True

            # Case 1: Leaf node (no children)
            if current.left is None and current.right is None:
                return None

            # Case 2: One child
            if current.left is None:
                return current.right
            if current.right is None:
                return current.left

            # Case 3: Two children
            # Find in-order successor (minimum node in right subtree)
            successor = self.min_node(current.right)
            if successor is not None:
                current.key = successor.key
                current.values = successor.values
                # Delete the successor from right subtree
                dummy_flag = [False]
                current.right = self._delete_recursive(current.right, successor.key, dummy_flag)
            return current

    def inorder_traversal(self) -> List[Tuple[Any, List[Any]]]:
        """
        Performs in-order traversal (Left -> Root -> Right).
        Returns a sorted list of (key, [values]) tuples.
        """
        results: List[Tuple[Any, List[Any]]] = []

        def _inorder(node: Optional[BSTNode]):
            if node is not None:
                _inorder(node.left)
                results.append((node.key, list(node.values)))
                _inorder(node.right)

        _inorder(self.root)
        return results

    def range_search(self, min_key: Any, max_key: Any) -> List[Any]:
        """
        Returns all values whose keys fall within the range [min_key, max_key] inclusive.
        Uses tree pruning to avoid exploring irrelevant subtrees.
        """
        matched_values: List[Any] = []

        def _range_search(node: Optional[BSTNode]):
            if node is None:
                return

            # If current key is greater than min_key, left subtree might have matches
            if node.key > min_key:
                _range_search(node.left)

            # If current key is in range [min_key, max_key], collect values
            if min_key <= node.key <= max_key:
                matched_values.extend(node.values)

            # If current key is less than max_key, right subtree might have matches
            if node.key < max_key:
                _range_search(node.right)

        _range_search(self.root)
        return matched_values

    def height(self) -> int:
        """Computes the height of the tree (empty tree has height 0)."""
        def _calc_height(node: Optional[BSTNode]) -> int:
            if node is None:
                return 0
            return 1 + max(_calc_height(node.left), _calc_height(node.right))

        return _calc_height(self.root)

    def clear(self) -> None:
        """Clears the tree."""
        self.root = None
        self._size = 0

    def __repr__(self) -> str:
        return f"BinarySearchTree(keys={self._size}, height={self.height()})"
