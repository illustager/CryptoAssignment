"""
核心工具函数：小素数表、Jacobi 符号、试除预筛等。
"""

import math
from typing import List


def _sieve(limit: int) -> List[int]:
    """Eratosthenes 筛法生成素数表。"""
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(limit ** 0.5) + 1):
        if is_prime[i]:
            step = i
            start = i * i
            is_prime[start:limit + 1:step] = [False] * ((limit - start) // step + 1)
    return [i for i, p in enumerate(is_prime) if p]


# 前 10000 个素数（最大值约 104729）
SMALL_PRIMES: List[int] = _sieve(105000)
assert len(SMALL_PRIMES) >= 10000, f"Generated only {len(SMALL_PRIMES)} primes"
SMALL_PRIMES = SMALL_PRIMES[:10000]

# 用 set 加速成员判断
_SMALL_PRIME_SET = set(SMALL_PRIMES)
_MAX_SMALL_PRIME = SMALL_PRIMES[-1]


def is_small_prime(n: int) -> bool:
    """快速判断 n 是否在前 10000 个素数中。"""
    if n <= _MAX_SMALL_PRIME:
        return n in _SMALL_PRIME_SET
    return False


def trial_division_small(n: int) -> bool:
    """
    用前 10000 个素数试除。
    返回 True 表示 n 能被某个小素数整除（即 n 是合数或小素数本身）。
    返回 False 表示 n 不能被任何小素数整除（仍需进一步检验）。
    """
    if n < 2:
        return True  # 0, 1 视为可被筛除
    limit = int(math.isqrt(n))
    for p in SMALL_PRIMES:
        if p > limit:
            break
        if n % p == 0:
            return True
    return False


def jacobi_symbol(a: int, n: int) -> int:
    """
    计算 Jacobi 符号 (a/n)。
    n 必须是正奇数。
    返回值：1（a 是模 n 的二次剩余），-1（非二次剩余），0（a 整除 n）。
    """
    if n <= 0 or n % 2 == 0:
        raise ValueError("Jacobi symbol denominator must be positive odd integer")

    a = a % n
    result = 1

    while a != 0:
        # 提取 a 中的因子 2
        while a % 2 == 0:
            a //= 2
            r = n % 8
            if r == 3 or r == 5:
                result = -result

        # 二次互反律
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a = a % n

    if n == 1:
        return result
    return 0
