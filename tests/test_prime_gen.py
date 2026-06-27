"""
测试 prime_gen.py：大素数生成。
"""

import pytest
from core.prime_gen import generate_random_odd, generate_prime, generate_prime_batch
from core.primality import miller_rabin


class TestGenerateRandomOdd:
    def test_correct_bit_length(self):
        for bits in [8, 16, 100, 200, 512]:
            n = generate_random_odd(bits)
            assert n.bit_length() == bits, f"Expected {bits}-bit number, got {n.bit_length()}-bit"

    def test_is_odd(self):
        for bits in [8, 16, 100]:
            n = generate_random_odd(bits)
            assert n % 2 == 1, "Generated number should be odd"


class TestGeneratePrime:
    def test_generate_160_bit_prime(self):
        """生成 160 位素数并验证素性。"""
        p = generate_prime(160, rounds=40)
        assert p.bit_length() == 160, f"Expected 160 bits, got {p.bit_length()}"
        is_prime, _ = miller_rabin(p, rounds=40)
        assert is_prime, "Generated number should pass Miller-Rabin"

    def test_generate_8_bit_prime(self):
        """生成 8 位素数（用于快速测试）。"""
        p = generate_prime(8, rounds=20)
        assert 7 < p < 512
        is_prime, _ = miller_rabin(p, rounds=20)
        assert is_prime

    def test_generated_primes_differ(self):
        """多次生成应得到不同的素数。"""
        primes = generate_prime_batch(128, 5, rounds=20)
        assert len(set(primes)) == 5, "All generated primes should be distinct"


class TestGeneratePrimeBatch:
    def test_batch_generation(self):
        primes = generate_prime_batch(64, 10, rounds=20)
        assert len(primes) == 10
        for p in primes:
            is_prime, _ = miller_rabin(p, rounds=20)
            assert is_prime, f"{p} should be prime"
