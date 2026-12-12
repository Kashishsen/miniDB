"""
MiniDB - Custom Algorithms
Module: sorting.py
Description: Custom implementations of Merge Sort and Quick Sort algorithms.
Educational Purpose: Demonstrates Divide-and-Conquer paradigm (O(N log N)).
Used by MiniDB for ORDER BY clauses, table grid sorting, and preparing data for binary search.
Crucial: Does NOT use Python's built-in sorted() or list.sort().
"""

import time
from typing import Any, List, Callable, Optional, Dict


class SortResult:
    """Contains sorted output along with algorithm runtime metrics."""

    def __init__(self, sorted_items: List[Any], comparisons: int, execution_time_ns: int, algorithm_name: str):
        self.sorted_items: List[Any] = sorted_items
        self.comparisons: int = comparisons
        self.execution_time_ns: int = execution_time_ns
        self.algorithm_name: str = algorithm_name

    @property
    def execution_time_ms(self) -> float:
        return self.execution_time_ns / 1_000_000.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm": self.algorithm_name,
            "item_count": len(self.sorted_items),
            "comparisons": self.comparisons,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }

    def __repr__(self) -> str:
        return (
            f"SortResult(algo='{self.algorithm_name}', count={len(self.sorted_items)}, "
            f"comparisons={self.comparisons}, time={self.execution_time_ms:.4f}ms)"
        )


def _get_extractor(key_extractor: Any) -> Callable[[Any], Any]:
    """Helper to convert column name or callable into a key extractor."""
    if isinstance(key_extractor, str):
        return lambda item: getattr(item, "get", lambda k: getattr(item, k, None))(key_extractor)
    elif callable(key_extractor):
        return key_extractor
    return lambda item: item


def _compare(val_a: Any, val_b: Any, counter: List[int]) -> int:
    """
    Compares two values handling None, numeric types, and strings safely.
    Increments comparison counter.
    Returns:
        -1 if a < b
         0 if a == b
         1 if a > b
    """
    counter[0] += 1

    # Handle None values (treated as smaller than any non-None)
    if val_a is None and val_b is None:
        return 0
    if val_a is None:
        return -1
    if val_b is None:
        return 1

    try:
        if val_a < val_b:
            return -1
        elif val_a > val_b:
            return 1
        return 0
    except TypeError:
        # Fallback comparison if types differ (e.g. str vs int)
        str_a = str(val_a)
        str_b = str(val_b)
        if str_a < str_b:
            return -1
        elif str_a > str_b:
            return 1
        return 0


# =====================================================================
# 1. MERGE SORT (Divide and Conquer, Stable, O(N log N))
# =====================================================================

def merge_sort(items: List[Any], key_extractor: Any = None, ascending: bool = True) -> SortResult:
    """
    Performs Merge Sort on a list of items or records.
    Time Complexity:
        Best Case: O(N log N)
        Average Case: O(N log N)
        Worst Case: O(N log N)
    Space Complexity: O(N) auxiliary
    Stability: Stable (preserves original order of equal keys)
    """
    start_time = time.perf_counter_ns()
    comparisons = [0]
    extractor = _get_extractor(key_extractor)

    # Work on a shallow copy to prevent modifying input in place unexpectedly
    working_list = list(items)

    def _merge_sort_recursive(arr: List[Any]) -> List[Any]:
        if len(arr) <= 1:
            return arr

        mid = len(arr) // 2
        left_half = _merge_sort_recursive(arr[:mid])
        right_half = _merge_sort_recursive(arr[mid:])

        return _merge(left_half, right_half)

    def _merge(left: List[Any], right: List[Any]) -> List[Any]:
        merged = []
        i = 0
        j = 0

        while i < len(left) and j < len(right):
            val_l = extractor(left[i])
            val_r = extractor(right[j])

            cmp = _compare(val_l, val_r, comparisons)

            if ascending:
                # <= condition ensures stability
                if cmp <= 0:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[j])
                    j += 1
            else:
                if cmp >= 0:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[j])
                    j += 1

        # Append remaining elements
        while i < len(left):
            merged.append(left[i])
            i += 1
        while j < len(right):
            merged.append(right[j])
            j += 1

        return merged

    sorted_list = _merge_sort_recursive(working_list)
    elapsed_ns = time.perf_counter_ns() - start_time
    return SortResult(sorted_list, comparisons[0], elapsed_ns, "Merge Sort")


# =====================================================================
# 2. QUICK SORT (Divide and Conquer, In-place Partition, O(N log N))
# =====================================================================

def quick_sort(items: List[Any], key_extractor: Any = None, ascending: bool = True) -> SortResult:
    """
    Performs Quick Sort with median-of-three / middle pivot partition.
    Time Complexity:
        Best Case: O(N log N)
        Average Case: O(N log N)
        Worst Case: O(N^2) (mitigated by balanced pivot selection)
    Space Complexity: O(log N) recursion stack
    Stability: Unstable
    """
    start_time = time.perf_counter_ns()
    comparisons = [0]
    extractor = _get_extractor(key_extractor)
    arr = list(items)

    def _quick_sort_recursive(low: int, high: int):
        if low < high:
            pivot_idx = _partition(low, high)
            _quick_sort_recursive(low, pivot_idx - 1)
            _quick_sort_recursive(pivot_idx + 1, high)

    def _partition(low: int, high: int) -> int:
        # Middle element as pivot to avoid O(N^2) on already sorted arrays
        mid = (low + high) // 2
        arr[mid], arr[high] = arr[high], arr[mid]
        pivot_val = extractor(arr[high])

        i = low - 1
        for j in range(low, high):
            current_val = extractor(arr[j])
            cmp = _compare(current_val, pivot_val, comparisons)

            if ascending:
                if cmp <= 0:
                    i += 1
                    arr[i], arr[j] = arr[j], arr[i]
            else:
                if cmp >= 0:
                    i += 1
                    arr[i], arr[j] = arr[j], arr[i]

        arr[i + 1], arr[high] = arr[high], arr[i + 1]
        return i + 1

    if len(arr) > 1:
        _quick_sort_recursive(0, len(arr) - 1)

    elapsed_ns = time.perf_counter_ns() - start_time
    return SortResult(arr, comparisons[0], elapsed_ns, "Quick Sort")
