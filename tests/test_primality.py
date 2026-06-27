"""
测试 primality.py：素性检验算法。
"""

import pytest
from core.primality import (
    miller_rabin, fermat_test, solovay_strassen, run_primality_tests,
    PrimalityResult
)

# 一些小素数（确定性正确）
KNOWN_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
                53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113]

# 一些小合数
KNOWN_COMPOSITES = [4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24, 25,
                    26, 27, 28, 30, 49, 77, 91, 119, 121, 143, 169, 187, 209]


class TestMillerRabin:
    def test_known_primes(self):
        for n in KNOWN_PRIMES:
            is_prime, _ = miller_rabin(n, rounds=10)
            assert is_prime, f"Miller-Rabin should recognize {n} as prime"

    def test_known_composites(self):
        for n in KNOWN_COMPOSITES:
            is_prime, _ = miller_rabin(n, rounds=10)
            assert not is_prime, f"Miller-Rabin should recognize {n} as composite"


class TestFermat:
    def test_known_primes(self):
        for n in KNOWN_PRIMES:
            is_prime, _ = fermat_test(n, rounds=10)
            assert is_prime, f"Fermat should recognize {n} as prime"

    def test_known_composites(self):
        for n in KNOWN_COMPOSITES:
            is_prime, _ = fermat_test(n, rounds=10)
            assert not is_prime, f"Fermat should recognize {n} as composite"

    def test_carmichael_number(self):
        """Carmichael 数 561 被试除预筛发现可被 3 整除，未到 Fermat 即被判定为合数。
        试除预筛弥补了 Fermat 的 Carmichael 缺陷。"""
        is_prime, _ = fermat_test(561, rounds=10)
        # 561 = 3 × 11 × 17，试除阶段就被 3 筛掉
        assert not is_prime, "Trial division catches Carmichael 561 before Fermat"


class TestSolovayStrassen:
    def test_known_primes(self):
        for n in KNOWN_PRIMES:
            is_prime, _ = solovay_strassen(n, rounds=10)
            assert is_prime, f"Solovay-Strassen should recognize {n} as prime"

    def test_known_composites(self):
        for n in KNOWN_COMPOSITES:
            is_prime, _ = solovay_strassen(n, rounds=10)
            assert not is_prime, f"Solovay-Strassen should recognize {n} as composite"


class TestPrimalityResult:
    def test_comprehensive_test(self):
        """综合检验应该对素数返回一致结果。"""
        result = run_primality_tests(101, rounds=20)
        assert result.verdict == "素数"
        assert result.miller_rabin[0] is True
        assert result.fermat[0] is True
        assert result.solovay_strassen[0] is True

    def test_comprehensive_test_composite(self):
        result = run_primality_tests(100, rounds=5)
        assert result.verdict == "合数"
        assert result.miller_rabin[0] is False

    def test_consistency_on_large_prime(self):
        """在 160 位素数上三种算法应一致。"""
        from core.prime_gen import generate_prime
        p = generate_prime(160, rounds=40)
        result = run_primality_tests(p, rounds=20)
        assert result.verdict == "素数", f"All algorithms should agree on a prime: {result}"
