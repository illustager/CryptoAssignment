"""
素性检验 Tab 页。
"""

import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem,
    QTextEdit, QHeaderView, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont

from core.primality import run_primality_tests


class PrimalityTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # ---- 标题 ----
        title = QLabel("素性检验")
        title.setProperty("heading", True)
        layout.addWidget(title)

        subtitle = QLabel("使用多种算法综合检验并对比结果。")
        subtitle.setProperty("subtitle", True)
        layout.addWidget(subtitle)

        # ---- 输入区 ----
        input_group = QGroupBox("输入")
        input_layout = QVBoxLayout(input_group)

        # 大整数输入
        self._input_edit = QTextEdit()
        self._input_edit.setPlaceholderText("在此粘贴待检验的十进制大整数…")
        self._input_edit.setMaximumHeight(80)
        self._input_edit.setFont(QFont("Consolas", 11))
        input_layout.addWidget(self._input_edit)

        # 参数 + 按钮行
        action_layout = QHBoxLayout()
        action_layout.setSpacing(12)

        rounds_label = QLabel("检验轮数:")
        action_layout.addWidget(rounds_label)
        self._rounds_spin = QSpinBox()
        self._rounds_spin.setRange(5, 200)
        self._rounds_spin.setValue(40)
        self._rounds_spin.setToolTip("每轮使误判率降至 1/4")
        action_layout.addWidget(self._rounds_spin)

        self._test_btn = QPushButton("开始检验")
        self._test_btn.setToolTip("用三种算法检验素性")
        self._test_btn.setMinimumWidth(120)
        self._test_btn.clicked.connect(self._on_test)
        action_layout.addWidget(self._test_btn)

        self._import_btn = QPushButton("从生成页导入")
        self._import_btn.setToolTip("从素数生成页导入最近生成的素数")
        self._import_btn.setProperty("secondary", True)
        self._import_btn.clicked.connect(self._on_import)
        action_layout.addWidget(self._import_btn)

        self._clear_btn = QPushButton("清空")
        self._clear_btn.setProperty("secondary", True)
        self._clear_btn.clicked.connect(self._on_clear)
        action_layout.addWidget(self._clear_btn)

        action_layout.addStretch()
        input_layout.addLayout(action_layout)
        layout.addWidget(input_group)

        # ---- 结果表格 ----
        result_group = QGroupBox("检验结果")
        result_layout = QVBoxLayout(result_group)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["算法", "判定结果", "耗时 (ms)", "说明"])
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self._table.setAlternatingRowColors(True)
        self._table.setStyleSheet(
            "QTableWidget { alternate-background-color: #f8f9fa; }"
        )
        result_layout.addWidget(self._table)

        # 综合判定
        self._verdict_label = QLabel("")
        self._verdict_label.setStyleSheet("font-size: 15px; font-weight: 700; padding: 8px;")
        result_layout.addWidget(self._verdict_label)

        layout.addWidget(result_group, stretch=1)

    def _on_test(self):
        text = self._input_edit.toPlainText().strip()
        text = text.replace(" ", "").replace("\n", "").replace("\r", "")
        if not text:
            self._verdict_label.setText("⚠ 请输入待检验数字")
            return

        try:
            n = int(text)
        except ValueError:
            self._verdict_label.setText("⚠ 输入不是有效的十进制整数")
            return

        rounds = self._rounds_spin.value()

        self._test_btn.setEnabled(False)
        self._test_btn.setText("检验中…")
        QApplication.processEvents()

        try:
            result = run_primality_tests(n, rounds)

            # 填充表格
            algorithms = [
                ("Miller-Rabin", result.miller_rabin, "概率检验，误判率 ≤ 4⁻ᵏ"),
                ("Fermat", result.fermat, "存在 Carmichael 数缺陷，但试除预筛可弥补"),
                ("Solovay-Strassen", result.solovay_strassen, "基于 Jacobi 符号，作为交叉验证"),
            ]

            self._table.setRowCount(len(algorithms))
            for row, (name, (is_prime, elapsed), desc) in enumerate(algorithms):
                self._table.setItem(row, 0, QTableWidgetItem(name))

                status_item = QTableWidgetItem("素数" if is_prime else "合数")
                if is_prime:
                    status_item.setForeground(QColor("#059669"))
                    status_item.setFont(QFont("", -1, QFont.Weight.Bold))
                else:
                    status_item.setForeground(QColor("#dc2626"))
                    status_item.setFont(QFont("", -1, QFont.Weight.Bold))
                self._table.setItem(row, 1, status_item)

                self._table.setItem(row, 2, QTableWidgetItem(f"{elapsed:.2f}"))
                self._table.setItem(row, 3, QTableWidgetItem(desc))

            # 综合判定
            verdict = result.verdict
            if verdict == "素数":
                self._verdict_label.setText("✅ 综合判定：素数")
                self._verdict_label.setStyleSheet(
                    "font-size: 15px; font-weight: 700; padding: 8px; color: #059669;"
                )
            elif verdict == "合数":
                self._verdict_label.setText("❌ 综合判定：合数")
                self._verdict_label.setStyleSheet(
                    "font-size: 15px; font-weight: 700; padding: 8px; color: #dc2626;"
                )
            else:
                self._verdict_label.setText(f"⚠ 综合判定：{verdict}")
                self._verdict_label.setStyleSheet(
                    "font-size: 15px; font-weight: 700; padding: 8px; color: #d97706;"
                )
        except Exception as e:
            self._verdict_label.setText(f"⚠ 检验出错：{e}")
        finally:
            self._test_btn.setEnabled(True)
            self._test_btn.setText("开始检验")

    def _on_import(self):
        """从素数生成 Tab 导入当前素数。"""
        main_win = self.window()
        if hasattr(main_win, 'prime_gen_tab'):
            p = main_win.prime_gen_tab.get_current_prime()
            if p is not None:
                self._input_edit.setPlainText(str(p))
                self._verdict_label.setText(f"已导入 {p.bit_length()}-bit 素数")
            else:
                self._verdict_label.setText("⚠ 生成页没有可导入的素数（请先生成单个素数）")

    def _on_clear(self):
        self._input_edit.clear()
        self._table.setRowCount(0)
        self._verdict_label.setText("")
