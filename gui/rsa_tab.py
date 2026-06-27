"""
RSA 密钥生成 Tab 页。
"""

import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QComboBox, QPushButton, QPlainTextEdit, QLineEdit,
    QApplication, QFrame, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from core.rsa_keygen import generate_rsa_keys, RSAKeyPair


class RSATab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._keys: RSAKeyPair | None = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # ---- 标题 ----
        title = QLabel("RSA 密钥生成")
        title.setProperty("heading", True)
        layout.addWidget(title)

        subtitle = QLabel("基于大素数生成算法自动生成 RSA 公私钥对，支持多种密钥长度。")
        subtitle.setProperty("subtitle", True)
        layout.addWidget(subtitle)

        # ---- 参数输入 ----
        param_group = QGroupBox("密钥参数")
        param_layout = QHBoxLayout(param_group)
        param_layout.setSpacing(16)

        bits_label = QLabel("密钥长度:")
        param_layout.addWidget(bits_label)

        self._bits_combo = QComboBox()
        self._bits_combo.addItems(["512", "1024", "2048", "4096"])
        self._bits_combo.setCurrentText("1024")
        self._bits_combo.setToolTip("RSA 模数 n 的二进制位数")
        param_layout.addWidget(self._bits_combo)

        self._gen_btn = QPushButton("生成密钥对")
        self._gen_btn.setMinimumWidth(140)
        self._gen_btn.clicked.connect(self._on_generate)
        param_layout.addWidget(self._gen_btn)

        self._copy_btn = QPushButton("复制所有参数")
        self._copy_btn.setProperty("secondary", True)
        self._copy_btn.clicked.connect(self._on_copy)
        param_layout.addWidget(self._copy_btn)

        param_layout.addStretch()
        layout.addWidget(param_group)

        # ---- 密钥输出 ----
        keys_group = QGroupBox("密钥参数")
        keys_layout = QVBoxLayout(keys_group)

        self._key_output = QPlainTextEdit()
        self._key_output.setReadOnly(True)
        self._key_output.setProperty("readonly", True)
        self._key_output.setFont(QFont("Consolas", 11))
        self._key_output.setMinimumHeight(220)
        self._key_output.setPlaceholderText("点击「生成密钥对」查看…")
        keys_layout.addWidget(self._key_output)

        layout.addWidget(keys_group)

        # ---- 加解密测试 ----
        test_group = QGroupBox("加解密验证")
        test_layout = QVBoxLayout(test_group)
        test_layout.setSpacing(8)

        # 明文输入
        plain_layout = QHBoxLayout()
        plain_layout.addWidget(QLabel("明文:"))
        self._plain_input = QLineEdit()
        self._plain_input.setPlaceholderText("输入要加密的文本或数字…")
        self._plain_input.returnPressed.connect(self._on_encrypt)
        plain_layout.addWidget(self._plain_input, stretch=1)
        test_layout.addLayout(plain_layout)

        # 加密 + 解密按钮
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self._encrypt_btn = QPushButton("加密")
        self._encrypt_btn.clicked.connect(self._on_encrypt)
        btn_row.addWidget(self._encrypt_btn)

        self._decrypt_btn = QPushButton("解密")
        self._decrypt_btn.clicked.connect(self._on_decrypt)
        btn_row.addWidget(self._decrypt_btn)

        btn_row.addStretch()
        test_layout.addLayout(btn_row)

        # 密文输出
        cipher_layout = QHBoxLayout()
        cipher_layout.addWidget(QLabel("密文:"))
        self._cipher_output = QLineEdit()
        self._cipher_output.setReadOnly(True)
        self._cipher_output.setFont(QFont("Consolas", 11))
        cipher_layout.addWidget(self._cipher_output, stretch=1)
        test_layout.addLayout(cipher_layout)

        # 解密输出
        dec_layout = QHBoxLayout()
        dec_layout.addWidget(QLabel("解密:"))
        self._dec_output = QLineEdit()
        self._dec_output.setReadOnly(True)
        dec_layout.addWidget(self._dec_output, stretch=1)
        test_layout.addLayout(dec_layout)

        self._test_status = QLabel("")
        self._test_status.setProperty("subtitle", True)
        test_layout.addWidget(self._test_status)

        layout.addWidget(test_group)

    def _on_generate(self):
        key_bits = int(self._bits_combo.currentText())

        self._gen_btn.setEnabled(False)
        self._gen_btn.setText("生成中…")
        QApplication.processEvents()

        try:
            start = time.perf_counter()
            self._keys = generate_rsa_keys(key_bits)
            elapsed = (time.perf_counter() - start) * 1000

            k = self._keys
            lines = [
                f"━━━ RSA {k.key_bits}-bit 密钥对 ━━━",
                f"生成耗时: {elapsed:.1f} ms",
                "",
                f"模数 n ({k.n.bit_length()} bits):",
                f"  十进制: {k.n}",
                "",
                f"公钥指数 e: {k.e}",
                f"私钥指数 d ({k.d.bit_length()} bits):",
                f"  十进制: {k.d}",
                "",
                f"素数 p ({k.p.bit_length()} bits): {k.p}",
                f"素数 q ({k.q.bit_length()} bits): {k.q}",
                "",
                f"验证: p × q == n ? {'✅ 是' if k.p * k.q == k.n else '❌ 否'}",
            ]
            self._key_output.setPlainText("\n".join(lines))
        except Exception as e:
            self._key_output.setPlainText(f"错误：{e}")
        finally:
            self._gen_btn.setEnabled(True)
            self._gen_btn.setText("生成密钥对")

    def _on_encrypt(self):
        if self._keys is None:
            self._test_status.setText("⚠ 请先生成密钥对")
            return

        plain = self._plain_input.text().strip()
        if not plain:
            self._test_status.setText("⚠ 请输入明文")
            return

        try:
            # 尝试解析为数字，否则作为文本
            if plain.isdigit():
                m = int(plain)
            else:
                m = int.from_bytes(plain.encode("utf-8"), byteorder="big")

            if m >= self._keys.n:
                self._test_status.setText("⚠ 明文过大（m ≥ n），请缩短")
                return

            c = pow(m, self._keys.e, self._keys.n)
            self._cipher_output.setText(str(c))
            self._dec_output.clear()
            self._test_status.setText("🔒 加密完成")
        except Exception as e:
            self._test_status.setText(f"⚠ 加密失败：{e}")

    def _on_decrypt(self):
        if self._keys is None:
            self._test_status.setText("⚠ 请先生成密钥对")
            return

        cipher_text = self._cipher_output.text().strip()
        if not cipher_text:
            self._test_status.setText("⚠ 请先生成密文")
            return

        try:
            c = int(cipher_text)
            m = pow(c, self._keys.d, self._keys.n)

            # 尝试解码为文本
            try:
                text = m.to_bytes((m.bit_length() + 7) // 8, "big").decode("utf-8")
                self._dec_output.setText(text)
            except (UnicodeDecodeError, ValueError):
                self._dec_output.setText(str(m))

            self._test_status.setText("🔓 解密完成")
        except Exception as e:
            self._test_status.setText(f"⚠ 解密失败：{e}")

    def _on_copy(self):
        text = self._key_output.toPlainText()
        if text.strip():
            QApplication.clipboard().setText(text)
