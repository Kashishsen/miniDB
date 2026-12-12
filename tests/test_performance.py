"""
Tests for Performance Benchmarking Suite.
"""

from utils.performance import PerformanceBenchmark


def test_performance_benchmark_execution():
    # Test benchmark on small synthetic dataset (100 records)
    results = PerformanceBenchmark.run_benchmark_for_size(100)
    assert len(results) == 4

    algos = [r.algorithm for r in results]
    assert "Linear Search" in algos
    assert "Binary Search" in algos
    assert "Hash Table Search" in algos
    assert "BST Search" in algos

    for r in results:
        assert r.found is True
        assert r.execution_time_ns >= 0
        assert r.comparisons >= 0
