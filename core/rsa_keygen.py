"""
RSA 密钥对生成。
"""

from dataclasses import dataclass

from core.prime_gen import generate_prime


@dataclass
class RSAKeyPair:
    """RSA 密钥对。"""
    n: int       # 模数
    e: int       # 公钥指数
    d: int       # 私钥指数
    p: int       # 素数 p
    q: int       # 素数 q
    key_bits: int = 0  # 实际密钥位数


def generate_rsa_keys(key_bits: int = 1024) -> RSAKeyPair:
    """
    生成 RSA 密钥对。

    Args:
        key_bits: RSA 模数 n 的位数（默认 1024）。

    Returns:
        RSAKeyPair 包含 n, e, d, p, q。
    """
    # p, q 各占 key_bits/2 位
    half_bits = key_bits // 2

    p = generate_prime(half_bits)
    # 确保 p != q（概率极低但保险起见）
    q = generate_prime(half_bits)
    while q == p:
        q = generate_prime(half_bits)

    n = p * q
    phi = (p - 1) * (q - 1)

    # 使用常用公钥指数 65537
    e = 65537

    # 确保 e 和 phi 互质
    # （65537 是素数，只需确认它不是 phi 的因子）
    while phi % e == 0:
        # 极低概率事件：换一对 p, q
        p = generate_prime(half_bits)
        q = generate_prime(half_bits)
        while q == p:
            q = generate_prime(half_bits)
        n = p * q
        phi = (p - 1) * (q - 1)

    # 计算私钥指数 d = e^(-1) mod phi
    d = pow(e, -1, phi)

    return RSAKeyPair(n=n, e=e, d=d, p=p, q=q, key_bits=n.bit_length())
