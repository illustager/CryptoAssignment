"""
素性检验算法：Miller-Rabin、Fermat、Solovay-Strassen。
"""

import random
import time
from dataclasses import dataclass, field
from typing import Tuple

from core.utils import jacobi_symbol, trial_division_small


@dataclass
class PrimalityResult:
    """素性检验统一结果。"""
    n: int
    rounds: int
    miller_rabin: Tuple[bool, float] = (False, 0.0)       # (is_prime, elapsed_ms)
    fermat: Tuple[bool, float] = (False, 0.0)
    solovay_strassen: Tuple[bool, float] = (False, 0.0)
    notes: str = ""

    @property
    def verdict(self) -> str:
        """综合判定。"""
        votes = [self.miller_rabin[0], self.fermat[0], self.solovay_strassen[0]]
        prime_votes = sum(votes)
        if prime_votes == 3:
            return "素数"
        elif prime_votes == 0:
            return "合数"
        else:
            return "可能素数（算法不一致）"


def miller_rabin(n: int, rounds: int = 40) -> Tuple[bool, float]:
    """
    Miller-Rabin 素性检验。
    返回 (is_prime, elapsed_ms)。
    """
    # 处理小数字
    if n < 2:
        return False, 0.0
    if n == 2:
        return True, 0.0
    if n % 2 == 0:
        return False, 0.0
    if n < 10:
        # 3, 5, 7 是素数；9 是合数
        return n in (3, 5, 7), 0.0

    # 用前 10000 个素数快速试除
    if trial_division_small(n):
        # 如果 n 本身是小素数，返回 True；否则是合数
        from core.utils import is_small_prime
        return is_small_prime(n), 0.0

    # 写 n-1 = d * 2^s
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    start = time.perf_counter()

    for _ in range(rounds):
        a = random.randrange(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            elapsed = (time.perf_counter() - start) * 1000
            return False, elapsed

    elapsed = (time.perf_counter() - start) * 1000
    return True, elapsed


def fermat_test(n: int, rounds: int = 40) -> Tuple[bool, float]:
    """
    Fermat 素性检验。
    返回 (is_prime, elapsed_ms)。
    注意：存在 Carmichael 数会导致误判。
    """
    if n < 2:
        return False, 0.0
    if n == 2:
        return True, 0.0
    if n % 2 == 0:
        return False, 0.0
    if n < 10:
        return n in (3, 5, 7), 0.0

    if trial_division_small(n):
        from core.utils import is_small_prime
        return is_small_prime(n), 0.0

    start = time.perf_counter()

    for _ in range(rounds):
        a = random.randrange(2, n - 2)
        if pow(a, n - 1, n) != 1:
            elapsed = (time.perf_counter() - start) * 1000
            return False, elapsed

    elapsed = (time.perf_counter() - start) * 1000
    return True, elapsed


def solovay_strassen(n: int, rounds: int = 40) -> Tuple[bool, float]:
    """
    Solovay-Strassen 素性检验。
    返回 (is_prime, elapsed_ms)。
    """
    if n < 2:
        return False, 0.0
    if n == 2:
        return True, 0.0
    if n % 2 == 0:
        return False, 0.0
    if n < 10:
        return n in (3, 5, 7), 0.0

    if trial_division_small(n):
        from core.utils import is_small_prime
        return is_small_prime(n), 0.0

    start = time.perf_counter()

    for _ in range(rounds):
        a = random.randrange(2, n - 2)
        jac = jacobi_symbol(a, n)
        if jac == 0:
            elapsed = (time.perf_counter() - start) * 1000
            return False, elapsed

        mod_result = pow(a, (n - 1) // 2, n)
        # 将 jac 映射到模 n 等价类
        expected = jac % n
        if mod_result != expected:
            elapsed = (time.perf_counter() - start) * 1000
            return False, elapsed

    elapsed = (time.perf_counter() - start) * 1000
    return True, elapsed


def run_primality_tests(n: int, rounds: int = 40) -> PrimalityResult:
    """
    用三种算法综合检验素性，返回包含各算法结果和耗时的对象。
    """
    result = PrimalityResult(n=n, rounds=rounds)

    # 先处理平凡情况
    if n < 2:
        result.miller_rabin = (False, 0.0)
        result.fermat = (False, 0.0)
        result.solovay_strassen = (False, 0.0)
        result.notes = "n < 2"
        return result
    if n == 2:
        result.miller_rabin = (True, 0.0)
        result.fermat = (True, 0.0)
        result.solovay_strassen = (True, 0.0)
        return result

    result.miller_rabin = miller_rabin(n, rounds)
    result.fermat = fermat_test(n, rounds)
    result.solovay_strassen = solovay_strassen(n, rounds)

    return result
