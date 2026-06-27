"""
素数生成 Tab 页。
"""

import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QPlainTextEdit, QApplication
)
from PyQt6.QtCore import Qt

from core.prime_gen import generate_prime, generate_prime_batch


class PrimeGenTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_prime: int | None = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # ---- 标题 ----
        title = QLabel("大素数生成")
        title.setProperty("heading", True)
        layout.addWidget(title)

        subtitle = QLabel("生成指定位数的十进制大素数（≥160 位），使用 Miller-Rabin 概率检验确保高置信度。")
        subtitle.setProperty("subtitle", True)
        layout.addWidget(subtitle)

        # ---- 参数输入卡片 ----
        param_group = QGroupBox("生成参数")
        param_layout = QHBoxLayout(param_group)
        param_layout.setSpacing(24)

        # 位数
        bits_layout = QVBoxLayout()
        bits_label = QLabel("二进制位数")
        bits_label.setProperty("subtitle", True)
        bits_layout.addWidget(bits_label)
        self._bits_spin = QSpinBox()
        self._bits_spin.setRange(8, 4096)
        self._bits_spin.setValue(160)
        self._bits_spin.setSingleStep(8)
        self._bits_spin.setToolTip("生成素数的二进制位数（8–4096）")
        bits_layout.addWidget(self._bits_spin)
        param_layout.addLayout(bits_layout)

        # 轮数
        rounds_layout = QVBoxLayout()
        rounds_label = QLabel("Miller-Rabin 轮数")
        rounds_label.setProperty("subtitle", True)
        rounds_layout.addWidget(rounds_label)
        self._rounds_spin = QSpinBox()
        self._rounds_spin.setRange(5, 200)
        self._rounds_spin.setValue(40)
        self._rounds_spin.setSingleStep(5)
        self._rounds_spin.setToolTip("每轮使误判率降至 1/4；40 轮误判率 < 10⁻²⁴")
        rounds_layout.addWidget(self._rounds_spin)
        param_layout.addLayout(rounds_layout)

        # 批量数量
        batch_layout = QVBoxLayout()
        batch_label = QLabel("批量数量")
        batch_label.setProperty("subtitle", True)
        batch_layout.addWidget(batch_label)
        self._count_spin = QSpinBox()
        self._count_spin.setRange(1, 1000)
        self._count_spin.setValue(1)
        self._count_spin.setToolTip("批量生成素数数量（=1 即单次生成）")
        batch_layout.addWidget(self._count_spin)
        param_layout.addLayout(batch_layout)

        param_layout.addStretch()
        layout.addWidget(param_group)

        # ---- 操作按钮 ----
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self._gen_btn = QPushButton("生成素数")
        self._gen_btn.setToolTip("开始生成大素数")
        self._gen_btn.setMinimumWidth(140)
        self._gen_btn.clicked.connect(self._on_generate)
        btn_layout.addWidget(self._gen_btn)

        self._copy_btn = QPushButton("复制")
        self._copy_btn.setToolTip("复制素数到剪贴板")
        self._copy_btn.setProperty("secondary", True)
        self._copy_btn.clicked.connect(self._on_copy)
        btn_layout.addWidget(self._copy_btn)

        self._export_btn = QPushButton("导出")
        self._export_btn.setToolTip("导出素数到文件")
        self._export_btn.setProperty("secondary", True)
        self._export_btn.clicked.connect(self._on_export)
        btn_layout.addWidget(self._export_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # ---- 输出区 ----
        out_group = QGroupBox("生成结果")
        out_layout = QVBoxLayout(out_group)

        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setProperty("readonly", True)
        self._output.setFont(self._output.font())
        self._output.setMinimumHeight(200)
        self._output.setPlaceholderText("点击「生成素数」查看结果…")
        out_layout.addWidget(self._output)

        self._stats_label = QLabel("")
        self._stats_label.setProperty("subtitle", True)
        out_layout.addWidget(self._stats_label)

        layout.addWidget(out_group, stretch=1)

    def _on_generate(self):
        bits = self._bits_spin.value()
        rounds = self._rounds_spin.value()
        count = self._count_spin.value()

        self._gen_btn.setEnabled(False)
        self._gen_btn.setText("生成中…")
        self._stats_label.setText("正在生成…")
        QApplication.processEvents()

        try:
            start = time.perf_counter()
            if count == 1:
                p = generate_prime(bits, rounds)
                primes = [p]
            else:
                primes = generate_prime_batch(bits, count, rounds)
            elapsed = (time.perf_counter() - start) * 1000

            self._current_prime = primes[0] if len(primes) == 1 else None

            lines = []
            for i, p in enumerate(primes):
                dec_str = str(p)
                # 每 10 位分组
                grouped = " ".join(
                    dec_str[j:j + 10] for j in range(0, len(dec_str), 10)
                )
                hex_str = hex(p)

                lines.append(f"━━━ 素数 #{i + 1} ━━━")
                lines.append(f"十进制 ({len(dec_str)} 位):")
                lines.append(grouped)
                lines.append(f"十六进制: {hex_str}")
                lines.append(f"二进制位数: {p.bit_length()}")
                lines.append("")

            self._output.setPlainText("\n".join(lines))
            self._stats_label.setText(
                f"生成 {len(primes)} 个素数，耗时 {elapsed:.1f} ms  |  "
                f"平均 {elapsed / len(primes):.1f} ms/个"
            )
        except Exception as e:
            self._output.setPlainText(f"错误：{e}")
            self._stats_label.setText("生成失败")
        finally:
            self._gen_btn.setEnabled(True)
            self._gen_btn.setText("生成素数")

    def _on_copy(self):
        text = self._output.toPlainText()
        if text.strip():
            QApplication.clipboard().setText(text)
            self._stats_label.setText("已复制到剪贴板")

    def _on_export(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "导出素数", "prime.txt", "文本文件 (*.txt);;所有文件 (*)"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._output.toPlainText())
            self._stats_label.setText(f"已导出到 {path}")

    def get_current_prime(self) -> int | None:
        """返回最近生成的素数（单次生成时有效）。"""
        return self._current_prime
