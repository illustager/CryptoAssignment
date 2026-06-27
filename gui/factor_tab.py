"""
大数分解 Tab 页。
"""

import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QComboBox, QDoubleSpinBox, QPushButton, QPlainTextEdit,
    QTextEdit, QApplication, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from core.factor import factorize


class FactorTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # ---- 标题 ----
        title = QLabel("大数分解")
        title.setProperty("heading", True)
        layout.addWidget(title)

        subtitle = QLabel("使用试除法、Pollard's Rho、Pollard's p-1 算法尝试分解合数。注意：大合数（≥160 位）通常无法在合理时间内完全分解。")
        subtitle.setProperty("subtitle", True)
        layout.addWidget(subtitle)

        # ---- 输入区 ----
        input_group = QGroupBox("输入")
        input_layout = QVBoxLayout(input_group)

        self._input_edit = QTextEdit()
        self._input_edit.setPlaceholderText("输入待分解的十进制合数…")
        self._input_edit.setMaximumHeight(80)
        self._input_edit.setFont(QFont("Consolas", 11))
        input_layout.addWidget(self._input_edit)

        # 参数行
        param_layout = QHBoxLayout()
        param_layout.setSpacing(16)

        param_layout.addWidget(QLabel("超时 (秒):"))
        self._timeout_spin = QDoubleSpinBox()
        self._timeout_spin.setRange(1, 300)
        self._timeout_spin.setValue(30)
        self._timeout_spin.setSingleStep(5)
        param_layout.addWidget(self._timeout_spin)

        param_layout.addWidget(QLabel("算法:"))
        self._algo_combo = QComboBox()
        self._algo_combo.addItems(["自动组合", "仅试除", "仅 Pollard's Rho", "仅 p-1"])
        param_layout.addWidget(self._algo_combo)

        self._start_btn = QPushButton("开始分解")
        self._start_btn.setMinimumWidth(120)
        self._start_btn.clicked.connect(self._on_start)
        param_layout.addWidget(self._start_btn)

        self._stop_btn = QPushButton("停止")
        self._stop_btn.setProperty("danger", True)
        self._stop_btn.clicked.connect(self._on_stop)
        param_layout.addWidget(self._stop_btn)

        param_layout.addStretch()
        input_layout.addLayout(param_layout)
        layout.addWidget(input_group)

        # ---- 进度条 ----
        self._progress = QProgressBar()
        self._progress.setVisible(False)
        layout.addWidget(self._progress)

        # ---- 输出区 ----
        out_group = QGroupBox("分解结果与日志")
        out_layout = QVBoxLayout(out_group)

        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setProperty("readonly", True)
        self._output.setFont(QFont("Consolas", 11))
        self._output.setMinimumHeight(200)
        self._output.setPlaceholderText("点击「开始分解」查看结果…")
        out_layout.addWidget(self._output)

        self._status_label = QLabel("")
        self._status_label.setProperty("subtitle", True)
        out_layout.addWidget(self._status_label)

        layout.addWidget(out_group, stretch=1)

    def _on_start(self):
        text = self._input_edit.toPlainText().strip()
        text = text.replace(" ", "").replace("\n", "").replace("\r", "")
        if not text:
            self._status_label.setText("⚠ 请输入待分解的数字")
            return

        try:
            n = int(text)
        except ValueError:
            self._status_label.setText("⚠ 输入不是有效的十进制整数")
            return

        timeout_s = self._timeout_spin.value()

        self._running = True
        self._start_btn.setEnabled(False)
        self._start_btn.setText("分解中…")
        self._progress.setVisible(True)
        self._progress.setRange(0, 0)  # indeterminate
        self._output.clear()
        self._status_label.setText("正在分解…")
        QApplication.processEvents()

        try:
            start = time.perf_counter()
            result = factorize(n, timeout_s)
            elapsed = (time.perf_counter() - start) * 1000

            if not self._running:
                self._output.appendPlainText("⚠ 用户中断")
                return

            lines = [f"━━━ 分解 n = {n} ━━━", ""]

            # 因子列表
            if result.factors:
                lines.append("因子列表:")
                for i, f in enumerate(sorted(result.factors), 1):
                    lines.append(f"  {i}. {f} ({f.bit_length()} bits)")
                from math import prod
                reconstructed = prod(result.factors)
                if reconstructed == n:
                    lines.append(f"\n✅ 验证通过: 所有因子之积 = n")
                else:
                    lines.append(f"\n⚠ 因子积 = {reconstructed} ≠ n")
            else:
                lines.append("未找到任何因子。")

            # 状态
            if result.complete:
                lines.append("\n状态: 完全分解 ✅")
            else:
                lines.append("\n状态: 部分分解 ⚠")

            lines.append(f"耗时: {elapsed:.1f} ms")

            # 日志
            if result.log:
                lines.append("\n━━━ 运行日志 ━━━")
                for log_line in result.log:
                    lines.append(f"  > {log_line}")

            self._output.setPlainText("\n".join(lines))
            self._status_label.setText(
                f"{'✅' if result.complete else '⚠'} "
                f"找到 {len(result.factors)} 个因子 | 耗时 {elapsed:.1f} ms"
            )
        except Exception as e:
            self._output.setPlainText(f"错误：{e}")
            self._status_label.setText("分解失败")
        finally:
            self._running = False
            self._start_btn.setEnabled(True)
            self._start_btn.setText("开始分解")
            self._progress.setVisible(False)

    def _on_stop(self):
        self._running = False
        self._status_label.setText("已请求停止")
