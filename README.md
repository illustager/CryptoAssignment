# 素数研究与分析工具

密码学实验课大作业 — 素数研究 GUI 程序。

## 功能

| 功能 | 说明 |
|------|------|
| 🔢 素数生成 | 随机生成 160+ 位十进制大素数，基于 Miller-Rabin 概率检验 |
| 🔍 素性检验 | Miller-Rabin / Fermat / Solovay-Strassen 三种算法综合对比 |
| 🔑 RSA 密钥 | 生成 RSA 公私钥对，支持加解密测试 |
| 🧩 大数分解 | 试除法 + Pollard's Rho + Pollard's p-1 组合分解 |
| 📊 统计可视化 | 素数分布直方图、间距分析、素数定理对比 |

## 安装与运行

```bash
# 安装依赖
python -m pip install PyQt6 matplotlib sympy

# 运行
python main.py
```

## 项目结构

```
crypto/
├── main.py              # 入口
├── core/                # 密码学核心算法
│   ├── utils.py         # 工具函数（小素数表、Jacobi 符号等）
│   ├── primality.py     # 素性检验算法
│   ├── prime_gen.py     # 大素数生成
│   ├── rsa_keygen.py    # RSA 密钥生成
│   └── factor.py        # 大数分解
├── gui/                 # GUI 界面
│   ├── main_window.py   # 主窗口
│   ├── styles.py        # 浅色主题 QSS
│   ├── prime_gen_tab.py
│   ├── primality_tab.py
│   ├── rsa_tab.py
│   ├── factor_tab.py
│   └── stats_tab.py
└── tests/               # 单元测试
```

## 运行测试

```bash
python -m pytest tests/ -v
```

## 技术栈

- Python 3.12 + PyQt6
- Miller-Rabin / Fermat / Solovay-Strassen 素性检验
- Pollard's Rho / p-1 分解算法
- matplotlib 数据可视化
