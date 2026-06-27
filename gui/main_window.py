"""
主窗口。
"""

from PyQt6.QtWidgets import (
    QMainWindow, QTabWidget, QStatusBar, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

from gui.styles import LIGHT_THEME_QSS
from gui.prime_gen_tab import PrimeGenTab
from gui.primality_tab import PrimalityTab
from gui.rsa_tab import RSATab
from gui.factor_tab import FactorTab
from gui.stats_tab import StatsTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("素数研究与分析工具")
        self.resize(1100, 750)
        self.setMinimumSize(900, 620)

        # 应用浅色主题
        self.setStyleSheet(LIGHT_THEME_QSS)

        # Tab 容器
        self._tabs = QTabWidget()
        self._tabs.setDocumentMode(True)
        self.setCentralWidget(self._tabs)

        self.prime_gen_tab = PrimeGenTab()
        self.primality_tab = PrimalityTab()
        self.rsa_tab = RSATab()
        self.factor_tab = FactorTab()
        self.stats_tab = StatsTab()

        self._tabs.addTab(self.prime_gen_tab, "素数生成")
        self._tabs.addTab(self.primality_tab, "素性检验")
        self._tabs.addTab(self.rsa_tab, "RSA 密钥")
        self._tabs.addTab(self.factor_tab, "大数分解")
        self._tabs.addTab(self.stats_tab, "统计可视化")

        # Phase 4 占位
        self._stats_tab = None

        # 状态栏
        self._status = QStatusBar()
        self._status.showMessage("就绪")
        self.setStatusBar(self._status)

    def status_message(self, msg: str):
        self._status.showMessage(msg)


def run():
    """启动 GUI。"""
    import sys
    app = QApplication(sys.argv)
    app.setApplicationName("PrimeResearch")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
