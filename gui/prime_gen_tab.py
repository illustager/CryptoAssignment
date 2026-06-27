"""
素数生成 Tab 页。
"""

import csv
import io
import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QApplication, QFileDialog
)
from PyQt6.QtCore import Qt

from core.prime_gen import generate_prime, generate_prime_batch


class PrimeGenTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._primes: list[int] = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # ---- 标题 ----
        title = QLabel("大素数生成")
        title.setProperty("heading", True)
        layout.addWidget(title)

        subtitle = QLabel("生成指定位数的十进制大素数。")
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
        rounds_label = QLabel("MR 轮数")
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

        self._export_btn = QPushButton("导出 CSV")
        self._export_btn.setToolTip("导出所有素数为 CSV 文件")
        self._export_btn.setProperty("secondary", True)
        self._export_btn.clicked.connect(self._on_export_csv)
        btn_layout.addWidget(self._export_btn)

        self._clear_btn = QPushButton("清空")
        self._clear_btn.setProperty("secondary", True)
        self._clear_btn.clicked.connect(self._on_clear)
        btn_layout.addWidget(self._clear_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # ---- 输出表格 ----
        out_group = QGroupBox("生成结果")
        out_layout = QVBoxLayout(out_group)

        self._table = QTableWidget(0, 5)
        self._table.setHorizontalHeaderLabels([
            "#", "十进制素数", "十进制位数", "二进制位数", "操作"
        ])
        self._table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self._table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self._table.setAlternatingRowColors(True)
        self._table.setStyleSheet(
            "QTableWidget { alternate-background-color: #f8f9fa; }"
        )
        out_layout.addWidget(self._table)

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
                self._primes = [p]
            else:
                self._primes = generate_prime_batch(bits, count, rounds)
            elapsed = (time.perf_counter() - start) * 1000

            # 填充表格
            self._table.setRowCount(len(self._primes))
            for i, p in enumerate(self._primes):
                # #
                self._table.setItem(i, 0, QTableWidgetItem(str(i + 1)))

                # 十进制素数（每 10 位分组便于阅读）
                dec_str = str(p)
                grouped = " ".join(
                    dec_str[j:j + 10] for j in range(0, len(dec_str), 10)
                )
                self._table.setItem(i, 1, QTableWidgetItem(grouped))

                # 十进制位数
                self._table.setItem(i, 2, QTableWidgetItem(str(len(dec_str))))

                # 二进制位数
                self._table.setItem(i, 3, QTableWidgetItem(str(p.bit_length())))

                # 操作 — 复制按钮
                copy_btn = QPushButton("复制")
                copy_btn.setProperty("secondary", True)
                copy_btn.setFixedWidth(60)
                copy_btn.setFixedHeight(28)
                copy_btn.setStyleSheet("QPushButton { font-size: 11px; padding: 2px 8px; }")
                copy_btn.clicked.connect(lambda checked, idx=i: self._on_copy_row(idx))
                self._table.setCellWidget(i, 4, copy_btn)

            self._stats_label.setText(
                f"生成 {len(self._primes)} 个素数，耗时 {elapsed:.1f} ms  |  "
                f"平均 {elapsed / len(self._primes):.1f} ms/个"
            )
        except Exception as e:
            self._stats_label.setText(f"生成失败: {e}")
        finally:
            self._gen_btn.setEnabled(True)
            self._gen_btn.setText("生成素数")

    def _on_copy_row(self, row: int):
        if 0 <= row < len(self._primes):
            QApplication.clipboard().setText(str(self._primes[row]))
            self._stats_label.setText(f"已复制第 {row + 1} 个素数到剪贴板")

    def _on_export_csv(self):
        if not self._primes:
            self._stats_label.setText("没有可导出的数据")
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "导出 CSV", "primes.csv", "CSV 文件 (*.csv);;所有文件 (*)"
        )
        if path:
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["序号", "十进制素数", "十进制位数", "二进制位数"])
                for i, p in enumerate(self._primes):
                    writer.writerow([i + 1, str(p), len(str(p)), p.bit_length()])
            self._stats_label.setText(f"已导出 {len(self._primes)} 条记录到 {path}")

    def _on_clear(self):
        self._primes = []
        self._table.setRowCount(0)
        self._stats_label.setText("")

    def get_current_prime(self) -> int | None:
        """返回最近生成的第一个素数。"""
        return self._primes[0] if self._primes else None
