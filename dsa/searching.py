

import time
from typing import Any, List, Optional, Tuple, Dict


class SearchResult:
    """Contains results of a search operation along with performance diagnostics."""

    def __init__(self, matches: List[Any], comparisons: int, execution_time_ns: int, algorithm_name: str):
        self.matches: List[Any] = matches
        self.comparisons: int = comparisons
        self.execution_time_ns: int = execution_time_ns
        self.algorithm_name: str = algorithm_name

    @property
    def execution_time_ms(self) -> float:
        """Returns execution time in milliseconds."""
        return self.execution_time_ns / 1_000_000.0

    @property
    def found(self) -> bool:
        """Returns True if at least one match was found."""
        return len(self.matches) > 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm": self.algorithm_name,
            "found": self.found,
            "match_count": len(self.matches),
            "comparisons": self.comparisons,
            "execution_time_ms": round(self.execution_time_ms, 4),
            "execution_time_ns": self.execution_time_ns,
        }

    def __repr__(self) -> str:
        return (
            f"SearchResult(algo='{self.algorithm_name}', found={self.found}, "
            f"matches={len(self.matches)}, comps={self.comparisons}, time={self.execution_time_ms:.4f}ms)"
        )


def linear_search(records: List[Any], key_extractor: Any, target_val: Any) -> SearchResult:
    """
    Performs Linear Search sequentially across records.
    Time Complexity:
        Best Case: O(1) (target is at index 0)
        Average Case: O(N/2)
        Worst Case: O(N) (target is at the end or not present)
    Space Complexity: O(1) auxiliary

    Args:
        records: List of items (e.g. Record objects or dicts)
        key_extractor: Column name (str) or callable extracting the comparable key
        target_val: The value being searched for

    Returns:
        SearchResult containing matching records and comparison count.
    """
    start_time = time.perf_counter_ns()
    comparisons = 0
    matches = []

    # Prepare extraction callable
    if isinstance(key_extractor, str):
        extractor = lambda item: getattr(item, "get", lambda k: getattr(item, k, None))(key_extractor)
    elif callable(key_extractor):
        extractor = key_extractor
    else:
        extractor = lambda item: item

    for record in records:
        comparisons += 1
        val = extractor(record)
        # Type-aware loose/strict match comparison
        if str(val) == str(target_val) or val == target_val:
            matches.append(record)

    elapsed_ns = time.perf_counter_ns() - start_time
    return SearchResult(matches, comparisons, elapsed_ns, "Linear Search")


def binary_search(sorted_records: List[Any], key_extractor: Any, target_val: Any) -> SearchResult:
    """
    Performs Binary Search on a pre-sorted list using divide-and-conquer.
    Prerequisite: Input list MUST be sorted by key_extractor in ascending order.
    Time Complexity:
        Best Case: O(1) (target is at midpoint)
        Average Case: O(log N)
        Worst Case: O(log N)
    Space Complexity: O(1) auxiliary iterative

    Args:
        sorted_records: List of sorted records
        key_extractor: Column name (str) or callable extracting the comparable key
        target_val: The value being searched for

    Returns:
        SearchResult containing matching record(s) and comparison count.
    """
    start_time = time.perf_counter_ns()
    comparisons = 0
    matches = []

    if not sorted_records:
        elapsed_ns = time.perf_counter_ns() - start_time
        return SearchResult([], 0, elapsed_ns, "Binary Search")

    if isinstance(key_extractor, str):
        extractor = lambda item: getattr(item, "get", lambda k: getattr(item, k, None))(key_extractor)
    elif callable(key_extractor):
        extractor = key_extractor
    else:
        extractor = lambda item: item

    # Attempt to cast target_val to the type of the first non-None record's field
    first_val = None
    for r in sorted_records:
        v = extractor(r)
        if v is not None:
            first_val = v
            break

    typed_target = target_val
    if first_val is not None:
        try:
            if isinstance(first_val, int):
                typed_target = int(target_val)
            elif isinstance(first_val, float):
                typed_target = float(target_val)
            elif isinstance(first_val, str):
                typed_target = str(target_val)
        except (ValueError, TypeError):
            typed_target = str(target_val)

    low = 0
    high = len(sorted_records) - 1
    found_index = -1

    while low <= high:
        mid = (low + high) // 2
        mid_val = extractor(sorted_records[mid])
        comparisons += 1

        # Normalize comparable values
        try:
            if mid_val == typed_target:
                found_index = mid
                break
            elif mid_val < typed_target:
                low = mid + 1
            else:
                high = mid - 1
        except TypeError:
            # Fallback to string comparison if types are incompatible
            if str(mid_val) == str(typed_target):
                found_index = mid
                break
            elif str(mid_val) < str(typed_target):
                low = mid + 1
            else:
                high = mid - 1

    # If found, scan adjacent elements to capture duplicate keys
    if found_index != -1:
        # Collect left duplicates
        i = found_index
        while i >= 0 and extractor(sorted_records[i]) == extractor(sorted_records[found_index]):
            matches.insert(0, sorted_records[i])
            i -= 1

        # Collect right duplicates
        i = found_index + 1
        while i < len(sorted_records) and extractor(sorted_records[i]) == extractor(sorted_records[found_index]):
            matches.append(sorted_records[i])
            i += 1

    elapsed_ns = time.perf_counter_ns() - start_time
    return SearchResult(matches, comparisons, elapsed_ns, "Binary Search")
