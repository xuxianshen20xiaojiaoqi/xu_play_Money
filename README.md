# 选股战法筛选器

## 项目结构

```
stock_screener/
├── backend/
│   └── main.py       ← 纯标准库，无需安装任何依赖
└── frontend/
    └── index.html    ← 直接浏览器打开
```

---

## 启动方式（两步）

### 第一步：启动后端

```bash
cd backend
python main.py
```

看到以下输出即表示成功：

```
==================================================
  选股战法筛选器 API  v2.0.0
  http://localhost:8000
  按 Ctrl+C 停止
==================================================
```

> ✅ 无需安装任何依赖，Python 3.6+ 即可直接运行

### 第二步：打开前端

直接用浏览器打开 `frontend/index.html`，在右上角输入 `http://localhost:8000` 点击「连接」。

---

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET  | `/` | 健康检查 |
| GET  | `/api/strategies` | 获取战法列表 |
| POST | `/api/screen` | 执行筛选 |
| GET  | `/api/stock/{code}` | 股票详情 |
| GET  | `/api/stats` | 市场统计 |

---

## 接入真实数据

将 `main.py` 顶部的 `STOCKS` 列表替换为 AKShare 数据：

```python
import akshare as ak   # pip install akshare

def load_stocks():
    df = ak.stock_zh_a_spot_em()
    # 按字段映射处理...
    return records

STOCKS = load_stocks()
```

---

> ⚠ 当前为模拟数据，仅供演示，不构成投资建议。
