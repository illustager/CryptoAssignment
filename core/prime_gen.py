"""
大素数生成：随机指定位数素数生成，支持批量模式。
"""

import random
import time
from typing import List

from core.utils import trial_division_small, is_small_prime
from core.primality import miller_rabin


def generate_random_odd(bits: int) -> int:
    """
    生成指定位数的随机奇数。
    最高位置 1 确保位数，最低位置 1 确保奇数。
    """
    n = random.getrandbits(bits)
    n |= (1 << (bits - 1))  # 置最高位
    n |= 1                   # 置最低位（确保奇数）
    return n


def generate_prime(bits: int, rounds: int = 40) -> int:
    """
    生成指定位数的（极可能）素数。

    算法：
    1. 生成随机奇数
    2. 用预生成的小素数表快速试除
    3. 通过 Miller-Rabin 检验确认
    4. 失败则取 +2 递增重试
    """
    if bits < 2:
        raise ValueError("bits must be at least 2")

    candidate = generate_random_odd(bits)
    attempts = 0
    max_attempts = 100000  # 安全上限

    while attempts < max_attempts:
        # 小素数试除预筛
        if not trial_division_small(candidate):
            # 通过初步筛选，执行 Miller-Rabin
            is_prime, _ = miller_rabin(candidate, rounds)
            if is_prime:
                return candidate

        candidate += 2
        # 确保不超出位数范围
        if candidate.bit_length() > bits:
            candidate = generate_random_odd(bits)

        attempts += 1

    raise RuntimeError(f"Failed to generate {bits}-bit prime after {max_attempts} attempts")


def generate_prime_batch(bits: int, count: int, rounds: int = 40) -> List[int]:
    """
    批量生成指定数量的同位数素数。
    """
    primes: List[int] = []
    for i in range(count):
        p = generate_prime(bits, rounds)
        primes.append(p)
    return primes
