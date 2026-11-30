# exsdk

**易行量化（exsdk）** 是面向期货与期权量化的轻量 Python SDK，由天至科技提供。

## 核心特性

- **本地直连任意 CTP**：交易密码留在本机，通过 `CtpAccount` 直连任意支持 CTP 协议的期货公司交易前置（支持生产与测评/仿真环境），实时同步资金、持仓、委托与成交。
- **自带全市场历史 K 线与 9999 主连**：内置全市场期货合约及 `9999` 主连历史 K 线（支持 `1m`、`5m`、`10m`、`15m`、`30m`、`1h`、`4h`、`1d`、`1w`、`mn`），支持按交易日批量下载为 `pandas.DataFrame` 并直接导出 CSV。
- **轻量 Python SDK**：采用极简同步事件驱动模型（`ExApi` + `watch_*` + `wait_update`），零重型框架依赖，几行代码即可完成行情订阅、K 线分析与 CTP 交易接入。

## 环境要求与安装

- **Python**：64 位 CPython `3.12` – `3.15`
- **系统架构**：Windows `x86_64` / Linux `x86_64` / macOS Apple Silicon `arm64`

```bash
pip install exsdk
```

安装完成后，前往 [skyzhi.com](https://skyzhi.com) 个人中心获取你的 SDK Token。

## 快速上手

### 1. 批量拉取历史 K 线（支持 9999 主连）

```python
from exsdk import ExApi

with ExApi(token="YOUR_TOKEN") as api:
    frame = api.tools.download_kline_data(
        symbol="SHFE.au9999",
        period="5m",
        start="20260901",
        end="20260930",
        limit=10000,
    )
    frame.to_csv("history_klines.csv", index=False, encoding="utf-8-sig")
    print("已导出 K 线行数:", len(frame))
```

### 2. 订阅实时行情

```python
import math
import time
from exsdk import ExApi

with ExApi(token="YOUR_TOKEN") as api:
    quote = api.watch_quote("SHFE.au9999")
    while True:
        if not api.wait_update(deadline=time.time() + 10):
            continue
        if quote.is_changing(["timestamp", "last_price"]):
            q = quote.data()
            if q.timestamp > 0 and math.isfinite(q.last_price):
                print(q.symbol, q.timestamp, q.last_price)
```

### 3. 本地直连 CTP 查资金与持仓

```python
import os
from exsdk import CtpAccount, ExApi

account = CtpAccount(
    broker_id=os.environ["CTP_BROKER_ID"],
    user_id=os.environ["CTP_USER_ID"],
    password=os.environ["CTP_PASSWORD"],
    front_url=os.environ["CTP_FRONT_URL"],
    app_id=os.environ["CTP_APP_ID"],
    auth_code=os.environ["CTP_AUTH_CODE"],
)

with ExApi(token="YOUR_TOKEN", account=account) as api:
    funds = api.watch_account()
    positions = api.watch_position()
    while api.trading_status() != "READY":
        api.wait_update()
    print("可用资金:", funds.data().available)
    print("持仓合约数:", len(positions.data()))
```

> 连接测评或仿真 CTP 前置时，可在 `CtpAccount(...)` 中传入 `is_production_mode=False`。

## 示例脚本

仓库 `examples/` 目录提供了可直接运行的完整示例脚本：

- [`examples/export_history_csv.py`](examples/export_history_csv.py)：批量分页拉取多个期货/主连合约历史 K 线并导出 CSV
- [`examples/quote_breakout_monitor.py`](examples/quote_breakout_monitor.py)：实时行情订阅与简单价格上下轨突破监控
- [`examples/ctp_account_positions.py`](examples/ctp_account_positions.py)：本地直连 SimNow / CTP 交易前置查询资金与持仓

## 官方资源与反馈

- **官方网站与开发文档**：[https://skyzhi.com](https://skyzhi.com)（首次登录免费享 15 天专业版体验）
- **问题反馈与建议**：[https://github.com/skyzhi-tech/exsdk/issues](https://github.com/skyzhi-tech/exsdk/issues)
