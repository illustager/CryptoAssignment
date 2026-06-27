"""
测试 factor.py：大数分解。
"""

import pytest
from core.factor import factorize, FactorizationResult


class TestFactorize:
    def test_factorize_small_composite(self):
        """分解 10403 = 101 × 103。"""
        result = factorize(10403, timeout_s=10)
        assert set(result.factors) == {101, 103}
        assert result.complete

    def test_factorize_with_small_factors(self):
        """分解含小因子的合数：2 * 2 * 3 * 5 * 9973。"""
        import math
        n = 2 * 2 * 3 * 5 * 9973  # = 598380
        result = factorize(n, timeout_s=10)
        assert result.complete
        from math import prod
        assert prod(result.factors) == n

    def test_factorize_prime(self):
        """对素数分解应返回自身。"""
        result = factorize(9973, timeout_s=10)
        assert result.complete
        assert result.factors == [9973]

    def test_factorize_semiprime(self):
        """分解半素数：两个 2 位素数之积。"""
        # 101 * 211 = 21311
        result = factorize(101 * 211, timeout_s=10)
        assert result.complete
        assert set(result.factors) == {101, 211}, f"Got {result.factors}"

    def test_factorize_result_structure(self):
        """验证返回结构的完整性。"""
        result = factorize(100, timeout_s=10)
        assert isinstance(result, FactorizationResult)
        assert result.n == 100
        assert result.elapsed_ms >= 0
        assert len(result.log) > 0
