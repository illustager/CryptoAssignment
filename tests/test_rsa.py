"""
测试 rsa_keygen.py：RSA 密钥生成。
"""

import pytest
from core.rsa_keygen import generate_rsa_keys, RSAKeyPair


class TestRSAKeyGeneration:
    def test_generate_512_bit_keys(self):
        """生成 512 位 RSA 密钥并验证基本属性。"""
        kb = 512
        keys = generate_rsa_keys(key_bits=kb)
        assert keys.n.bit_length() >= kb - 1  # 两 256 位素数之积可能为 511 位
        assert keys.p.bit_length() >= 256
        assert keys.q.bit_length() >= 256
        assert keys.p != keys.q
        assert keys.e == 65537
        assert keys.n == keys.p * keys.q

    def test_encrypt_decrypt_roundtrip(self):
        """加解密往返测试。"""
        keys = generate_rsa_keys(key_bits=512)

        # 测试几个消息
        messages = [42, 12345, 99999999]
        for m in messages:
            # 加密
            c = pow(m, keys.e, keys.n)
            # 解密
            m2 = pow(c, keys.d, keys.n)
            assert m == m2, f"Roundtrip failed: {m} -> {c} -> {m2}"

    def test_encrypt_decrypt_random_bytes(self):
        """对随机数据做加解密往返。"""
        keys = generate_rsa_keys(key_bits=512)

        m = int.from_bytes(b"Hello, RSA!", byteorder='big')
        # 确保 m < n
        assert m < keys.n
        c = pow(m, keys.e, keys.n)
        m2 = pow(c, keys.d, keys.n)
        assert m == m2
        assert m2.to_bytes((m2.bit_length() + 7) // 8, 'big') == b"Hello, RSA!"

    def test_keys_different_each_time(self):
        """每次生成的密钥对应不同。"""
        keys1 = generate_rsa_keys(key_bits=512)
        keys2 = generate_rsa_keys(key_bits=512)
        assert keys1.n != keys2.n, "Different generations should yield different keys"
