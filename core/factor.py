"""
大数分解：试除法、Pollard's Rho、Pollard's p-1。
"""

import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Tuple

from core.utils import SMALL_PRIMES


@dataclass
class FactorizationResult:
    """分解结果。"""
    n: int
    factors: List[int] = field(default_factory=list)
    elapsed_ms: float = 0.0
    complete: bool = False     # 是否完全分解
    method: str = ""
    log: List[str] = field(default_factory=list)


def _is_probable_prime(n: int) -> bool:
    """快速判断 n 是否（极可能）为素数（用于分解过程中的判断）。"""
    from core.primality import miller_rabin
    if n < 2:
        return False
    is_p, _ = miller_rabin(n, rounds=20)
    return is_p


def trial_division_factor(n: int, limit: int = 1000000) -> Tuple[List[int], int]:
    """
    用前 10000 个素数试除，找到所有小因子。
    返回 (因子列表, 剩余未分解部分)。
    """
    factors: List[int] = []
    remaining = n
    limit_val = min(limit, int(math.isqrt(remaining)))

    for p in SMALL_PRIMES:
        if p > limit_val:
            break
        while remaining % p == 0:
            factors.append(p)
            remaining //= p
            limit_val = min(limit_val, int(math.isqrt(remaining)))

    return factors, remaining


def _gcd(a: int, b: int) -> int:
    """欧几里得算法。"""
    return math.gcd(a, b)


def pollard_rho(n: int, timeout_s: float = 30.0) -> Tuple[List[int], int, str]:
    """
    Pollard's Rho 算法寻找 n 的一个非平凡因子。
    返回 (因子列表, 剩余未分解部分, 日志行)。
    """
    if n % 2 == 0:
        return [2], n // 2, "n 为偶数，找到因子 2"
    if _is_probable_prime(n):
        return [n], 1, f"{n} 本身是（可能）素数"

    start = time.perf_counter()

    # 尝试多次，每次用不同的参数
    for attempt in range(5):
        if time.perf_counter() - start > timeout_s:
            return [], n, "Pollard's Rho 超时"

        c = random.randint(1, n - 1)
        f = lambda x: (pow(x, 2, n) + c) % n
        x = random.randint(0, n - 1)
        y = x
        d = 1

        while d == 1:
            x = f(x)
            y = f(f(y))
            d = _gcd(abs(x - y), n)

            if time.perf_counter() - start > timeout_s:
                return [], n, "Pollard's Rho 超时"

        if d != n:
            factors = [d]
            remaining = n // d
            # 继续分解剩余部分
            if _is_probable_prime(remaining):
                factors.append(remaining)
                return factors, 1, f"Rho 找到因子 {d}，余因子 {remaining} 为素数"
            return factors, remaining, f"Rho 找到因子 {d}，余因子 {remaining} 待进一步分解"

    return [], n, "Pollard's Rho 多次尝试未找到因子"


def pollard_p_minus_1(n: int, B: int = 50000, timeout_s: float = 30.0) -> Tuple[List[int], int, str]:
    """
    Pollard's p-1 算法。
    当 p-1 是 B-smooth 时有效。
    """
    if n % 2 == 0:
        return [2], n // 2, "n 为偶数，找到因子 2"
    if _is_probable_prime(n):
        return [n], 1, f"{n} 本身是（可能）素数"

    start = time.perf_counter()

    # 从小素数表生成 a
    a = 2
    for p in SMALL_PRIMES:
        if p > B:
            break
        if time.perf_counter() - start > timeout_s:
            return [], n, "Pollard's p-1 超时"

        # a = a^(p^k) mod n，其中 p^k <= B
        exponent = p
        while exponent <= B:
            a = pow(a, p, n)
            exponent *= p

        g = _gcd(a - 1, n)
        if 1 < g < n:
            factors = [g]
            remaining = n // g
            if _is_probable_prime(remaining):
                factors.append(remaining)
                return factors, 1, f"p-1 找到因子 {g}，余因子 {remaining} 为素数"
            return factors, remaining, f"p-1 找到因子 {g}，余因子 {remaining} 待进一步分解"

    return [], n, f"p-1 未找到因子（B={B}）"


def factorize(n: int, timeout_s: float = 30.0, method: str = "auto") -> FactorizationResult:
    """
    分解算法调度。
    method: "auto" | "trial" | "rho" | "p-1"
    """
    method_labels = {
        "auto": "自动组合",
        "trial": "试除法",
        "rho": "Pollard's Rho",
        "p-1": "Pollard's p-1",
    }
    result = FactorizationResult(n=n, method=method_labels.get(method, method))
    start = time.perf_counter()

    def elapsed() -> float:
        return time.perf_counter() - start

    def check_timeout() -> bool:
        return elapsed() > timeout_s

    # ── 验证函数 ──
    def finalize():
        result.elapsed_ms = elapsed() * 1000
        from math import prod
        if result.factors and prod(result.factors) == n:
            result.complete = True

    # ── 仅试除 ──
    if method == "trial":
        factors, remaining = trial_division_factor(n)
        result.factors = factors
        if remaining > 1:
            if _is_probable_prime(remaining):
                result.factors.append(remaining)
                result.log.append(f"余数 {remaining} 为素数")
            else:
                result.log.append(f"剩余 {remaining} 无法试除分解")
        result.log.append(f"试除法完成，找到 {len(result.factors)} 个因子")
        finalize()
        return result

    # ── 仅 Pollard's Rho ──
    if method == "rho":
        remaining = n
        while remaining > 1 and not check_timeout():
            if _is_probable_prime(remaining):
                result.factors.append(remaining)
                result.log.append(f"余数 {remaining} 为素数")
                remaining = 1
                break
            rho_factors, remaining, log_msg = pollard_rho(remaining, timeout_s - elapsed())
            result.log.append(log_msg)
            if rho_factors:
                result.factors.extend(rho_factors)
            else:
                break
        if remaining > 1:
            if _is_probable_prime(remaining):
                result.factors.append(remaining)
            else:
                result.log.append(f"剩余 {remaining} Rho 未分解")
        finalize()
        return result

    # ── 仅 Pollard's p-1 ──
    if method == "p-1":
        remaining = n
        while remaining > 1 and not check_timeout():
            if _is_probable_prime(remaining):
                result.factors.append(remaining)
                result.log.append(f"余数 {remaining} 为素数")
                remaining = 1
                break
            p1_factors, remaining, log_msg = pollard_p_minus_1(remaining, timeout_s=timeout_s - elapsed())
            result.log.append(log_msg)
            if p1_factors:
                result.factors.extend(p1_factors)
            else:
                break
        if remaining > 1:
            if _is_probable_prime(remaining):
                result.factors.append(remaining)
            else:
                result.log.append(f"剩余 {remaining} p-1 未分解")
        finalize()
        return result

    # ── 自动组合 (method == "auto") ──
    remaining = n

    # Step 1: 试除法找小因子
    small_factors, remaining = trial_division_factor(remaining)
    result.factors.extend(small_factors)
    if small_factors:
        result.log.append(f"试除找到 {len(small_factors)} 个小因子: {small_factors}")
    else:
        result.log.append("试除未找到小因子")

    if remaining == 1:
        result.complete = True
        result.elapsed_ms = elapsed() * 1000
        result.log.append("分解完成（全部为小因子）")
        return result

    # Step 2: Pollard's Rho
    while remaining > 1 and not check_timeout():
        if _is_probable_prime(remaining):
            result.factors.append(remaining)
            result.log.append(f"余数 {remaining} 为素数，分解完成")
            result.complete = True
            remaining = 1
            break

        rho_factors, remaining, log_msg = pollard_rho(remaining, timeout_s - elapsed())
        result.log.append(log_msg)
        if rho_factors:
            result.factors.extend(rho_factors)
        else:
            break

    # Step 3: 剩余部分尝试 Pollard's p-1
    if remaining > 1 and not check_timeout() and not _is_probable_prime(remaining):
        p1_factors, remaining, log_msg = pollard_p_minus_1(remaining, timeout_s=timeout_s - elapsed())
        result.log.append(log_msg)
        if p1_factors:
            result.factors.extend(p1_factors)
        else:
            if remaining > 1:
                result.log.append(f"剩余 {remaining} 无法在时间限制内分解")

    if remaining > 1:
        if _is_probable_prime(remaining):
            result.factors.append(remaining)
            result.log.append(f"余数 {remaining} 判定为素数")
            result.complete = True
        else:
            result.log.append(f"余数 {remaining} 为合数但未能分解")

    finalize()
    return result
