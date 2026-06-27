"""
浅色主题 QSS 样式表。
"""

LIGHT_THEME_QSS = """
QWidget {
    background-color: #f8f9fa;
    color: #1e293b;
    font-family: "Segoe UI", "Microsoft YaHei";
    font-size: 13px;
}

/* 输入框 */
QLineEdit, QSpinBox, QTextEdit, QPlainTextEdit {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px 12px;
    font-family: "Consolas", "Cascadia Code", monospace;
    font-size: 13px;
    color: #1e293b;
}
QLineEdit:focus, QSpinBox:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #6366f1;
    border-width: 2px;
    padding: 7px 11px;
}

/* SpinBox — 现代化紧凑箭头 */
QSpinBox {
    padding-right: 20px;
    min-height: 32px;
}
QSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 18px;
    border: none;
    border-left: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    border-top-right-radius: 6px;
    background: #f8f9fa;
}
QSpinBox::up-button:hover {
    background: #e2e8f0;
}
QSpinBox::up-arrow {
    width: 8px;
    height: 8px;
}
QSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 18px;
    border: none;
    border-left: 1px solid #e2e8f0;
    border-bottom-right-radius: 6px;
    background: #f8f9fa;
}
QSpinBox::down-button:hover {
    background: #e2e8f0;
}
QSpinBox::down-arrow {
    width: 8px;
    height: 8px;
}

/* 按钮 — 主要 */
QPushButton {
    background: #6366f1;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-weight: 600;
    font-size: 13px;
}
QPushButton:hover {
    background: #4f46e5;
}
QPushButton:pressed {
    background: #4338ca;
}
QPushButton:disabled {
    background: #cbd5e1;
    color: #94a3b8;
}

/* 按钮 — 次要/轮廓风格 */
QPushButton[secondary="true"] {
    background: #ffffff;
    color: #6366f1;
    border: 1px solid #6366f1;
}
QPushButton[secondary="true"]:hover {
    background: #eef2ff;
}

/* 按钮 — 成功/绿色 */
QPushButton[success="true"] {
    background: #059669;
}
QPushButton[success="true"]:hover {
    background: #047857;
}

/* 按钮 — 危险/红色 */
QPushButton[danger="true"] {
    background: #dc2626;
}
QPushButton[danger="true"]:hover {
    background: #b91c1c;
}

/* Tab 栏 */
QTabWidget::pane {
    border: 1px solid #e2e8f0;
    background: #ffffff;
    border-radius: 10px;
    top: -1px;
}
QTabBar::tab {
    background: #f1f5f9;
    color: #64748b;
    padding: 10px 24px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 3px;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #ffffff;
    color: #6366f1;
    border-bottom: 2px solid #6366f1;
}
QTabBar::tab:hover:!selected {
    color: #1e293b;
    background: #e2e8f0;
}

/* QFrame 卡片 */
QFrame[card="true"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 16px;
}

/* 表格 */
QTableWidget {
    background: #ffffff;
    gridline-color: #e2e8f0;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
}
QTableWidget::item {
    padding: 8px 12px;
}
QHeaderView::section {
    background: #f8f9fa;
    color: #64748b;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #e2e8f0;
    font-weight: 600;
    font-size: 13px;
}

/* 状态栏 */
QStatusBar {
    background: #ffffff;
    color: #64748b;
    border-top: 1px solid #e2e8f0;
    padding: 4px 12px;
}

/* 进度条 */
QProgressBar {
    background: #f1f5f9;
    border-radius: 4px;
    text-align: center;
    border: none;
    color: #64748b;
    height: 8px;
}
QProgressBar::chunk {
    background: #6366f1;
    border-radius: 4px;
}

/* 分组框 */
QGroupBox {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    margin-top: 16px;
    padding: 24px 16px 16px 16px;
    font-weight: 700;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 8px;
    color: #6366f1;
}

/* 标签 */
QLabel[heading="true"] {
    font-size: 18px;
    font-weight: 700;
    color: #1e293b;
}
QLabel[subtitle="true"] {
    font-size: 12px;
    color: #64748b;
}

/* QPlainTextEdit 输出/只读样式 */
QPlainTextEdit[readonly="true"] {
    background: #f8f9fa;
    color: #1e293b;
    border: 1px solid #e2e8f0;
}

/* 滚动条 */
QScrollBar:vertical {
    background: #f8f9fa;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: #f8f9fa;
    height: 10px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #cbd5e1;
    border-radius: 5px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background: #94a3b8;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}
"""
