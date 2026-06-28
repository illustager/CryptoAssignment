# CryptoAssignment

《密码学实验》课程大作业。

## 运行

```bash
# 安装依赖
python -m pip install fastapi uvicorn sympy

# 启动服务
python server.py
```

浏览器访问 `http://localhost:8000`。

## 测试

```bash
python -m pytest tests/ -v
```

## 项目结构

```
crypto/
├── server.py              # FastAPI 入口
├── requirements.txt
├── core/                  # 密码学核心算法库
│   ├── utils.py           # 素数表生成、Jacobi 符号
│   ├── primality.py       # Miller-Rabin / Fermat / Solovay-Strassen
│   ├── prime_gen.py       # 大素数生成
│   ├── factor.py          # 试除 / Pollard's Rho / Pollard's p-1
│   └── rsa_keygen.py      # RSA 密钥生成（扩展模块）
├── static/                # 前端：HTML + CSS + JS
└── tests/                 # 单元测试
```
