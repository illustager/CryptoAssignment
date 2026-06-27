"""
素数统计可视化 Tab 页。
"""

import math
import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QApplication, QSizePolicy
)
from PyQt6.QtCore import Qt

import matplotlib
matplotlib.use("QtAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar

from core.prime_gen import generate_prime_batch


class StatsTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # ---- 标题 ----
        title = QLabel("素数统计与可视化")
        title.setProperty("heading", True)
        layout.addWidget(title)

        subtitle = QLabel("批量生成素数并分析其分布规律，包括密度、间距以及与素数定理 π(x) ≈ x/ln(x) 的对比。")
        subtitle.setProperty("subtitle", True)
        layout.addWidget(subtitle)

        # ---- 控制区 ----
        ctrl_group = QGroupBox("统计参数")
        ctrl_layout = QHBoxLayout(ctrl_group)
        ctrl_layout.setSpacing(16)

        ctrl_layout.addWidget(QLabel("二进制位数:"))
        self._bits_spin = QSpinBox()
        self._bits_spin.setRange(8, 256)
        self._bits_spin.setValue(32)
        self._bits_spin.setSingleStep(8)
        self._bits_spin.setToolTip("生成素数的位数（建议 ≤ 128 保证批量速度）")
        ctrl_layout.addWidget(self._bits_spin)

        ctrl_layout.addWidget(QLabel("生成数量:"))
        self._count_spin = QSpinBox()
        self._count_spin.setRange(10, 2000)
        self._count_spin.setValue(100)
        self._count_spin.setSingleStep(50)
        ctrl_layout.addWidget(self._count_spin)

        self._gen_btn = QPushButton("开始统计")
        self._gen_btn.setMinimumWidth(120)
        self._gen_btn.clicked.connect(self._on_generate)
        ctrl_layout.addWidget(self._gen_btn)

        ctrl_layout.addStretch()
        layout.addWidget(ctrl_group)

        # ---- 统计摘要 ----
        self._summary_label = QLabel("")
        self._summary_label.setStyleSheet(
            "padding: 12px; background: #ffffff; border: 1px solid #e2e8f0; "
            "border-radius: 8px; font-size: 13px; color: #1e293b;"
        )
        self._summary_label.setWordWrap(True)
        layout.addWidget(self._summary_label)

        # ---- Matplotlib 图表 ----
        chart_group = QGroupBox("可视化图表")
        chart_layout = QVBoxLayout(chart_group)
        chart_layout.setContentsMargins(4, 8, 4, 4)

        self._figure = Figure(figsize=(10, 9), dpi=100)
        self._figure.set_tight_layout(True)
        self._canvas = FigureCanvas(self._figure)
        self._canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        chart_layout.addWidget(self._canvas)

        # Matplotlib 工具栏
        toolbar = NavToolbar(self._canvas, self)
        toolbar.setStyleSheet("background: #f8f9fa; border: none;")
        chart_layout.addWidget(toolbar)

        layout.addWidget(chart_group, stretch=1)

    def _on_generate(self):
        bits = self._bits_spin.value()
        count = self._count_spin.value()

        self._gen_btn.setEnabled(False)
        self._gen_btn.setText("计算中…")
        self._summary_label.setText("正在生成素数并计算统计…")
        QApplication.processEvents()

        try:
            start = time.perf_counter()
            primes = generate_prime_batch(bits, count, rounds=20)
            elapsed = (time.perf_counter() - start) * 1000

            sorted_primes = sorted(primes)
            gaps = [sorted_primes[i + 1] - sorted_primes[i] for i in range(count - 1)]

            min_val = min(primes)
            max_val = max(primes)
            avg_gap = sum(gaps) / len(gaps) if gaps else 0
            max_gap = max(gaps) if gaps else 0
            density = count / (max_val - min_val) if max_val > min_val else 0

            # 摘要
            summary_lines = [
                f"生成 {count} 个 {bits}-bit 素数 | 耗时 {elapsed:.0f} ms",
                f"范围: {min_val} ~ {max_val} (差值 {max_val - min_val:,})",
                f"平均间距: {avg_gap:.1f} | 最大间距: {max_gap:,} | 密度: {density:.6f}",
                f"素数定理预测密度 π(x) ≈ x/ln(x): 约 {1.0 / math.log((min_val + max_val) / 2):.6f}",
            ]
            self._summary_label.setText("\n".join(summary_lines))

            # 绘图
            self._figure.clear()

            # 子图 1: 素数分布直方图
            ax1 = self._figure.add_subplot(3, 1, 1)
            n_bins = min(40, max(10, count // 10))
            ax1.hist(primes, bins=n_bins, color="#6366f1", edgecolor="white", alpha=0.85)
            ax1.set_title(f"素数分布直方图（{count} 个 {bits}-bit 素数）", fontweight="bold", color="#1e293b")
            ax1.set_xlabel("数值")
            ax1.set_ylabel("频数")
            ax1.ticklabel_format(style="scientific", axis="x", scilimits=(0, 0))
            ax1.spines["top"].set_visible(False)
            ax1.spines["right"].set_visible(False)

            # 子图 2: 素数间距散点图
            ax2 = self._figure.add_subplot(3, 1, 2)
            x_vals = list(range(1, len(gaps) + 1))
            ax2.scatter(x_vals, gaps, s=8, color="#7c3aed", alpha=0.6, edgecolors="none")
            ax2.axhline(y=avg_gap, color="#dc2626", linestyle="--", linewidth=1, label=f"平均间距 {avg_gap:.1f}")
            ax2.set_title(f"素数间距分布（范围 {avg_gap:.0f} ± {max_gap - avg_gap:.0f}）", fontweight="bold", color="#1e293b")
            ax2.set_xlabel("素数序号")
            ax2.set_ylabel("间距")
            ax2.legend()
            ax2.spines["top"].set_visible(False)
            ax2.spines["right"].set_visible(False)

            # 子图 3: π(x) 曲线 vs x/ln(x)
            ax3 = self._figure.add_subplot(3, 1, 3)
            # 采样
            sample_n = min(200, count)
            step = max(1, count // sample_n)
            indices = list(range(0, count, step))
            x_sample = [sorted_primes[i] for i in indices]
            pi_x = [i + 1 for i in indices]

            ax3.plot(x_sample, pi_x, color="#6366f1", linewidth=2, label=f"π(x) — 实际")
            # x/ln(x) 预测
            theoretical = [val / math.log(val) if val > 1 else 0 for val in x_sample]
            ax3.plot(x_sample, theoretical, color="#f59e0b", linewidth=2, linestyle="--",
                     label="x / ln(x) — 素数定理")
            ax3.set_title("素数定理对比: π(x) vs x / ln(x)", fontweight="bold", color="#1e293b")
            ax3.set_xlabel("x")
            ax3.set_ylabel("素数个数")
            ax3.legend()
            ax3.spines["top"].set_visible(False)
            ax3.spines["right"].set_visible(False)

            self._figure.tight_layout()
            self._canvas.draw()

        except Exception as e:
            self._summary_label.setText(f"⚠ 统计出错：{e}")
        finally:
            self._gen_btn.setEnabled(True)
            self._gen_btn.setText("开始统计")
