# exsdk — 易行量化 Python 期货与期权量化 SDK

> **本地直连任意 CTP · 全市场实时行情与历史 K 线（含 9999 主连）· 轻量 Python SDK**
>
> *Lightweight Python SDK for China futures & options quantitative trading — local direct CTP connection, real-time quotes/ticks & K-lines, full-market historical K-lines, and 9999 main continuous contracts.*

**exsdk（易行量化）** 是由天至科技（[skyzhi.com](https://skyzhi.com)）提供的中国期货与期权量化 Python SDK。它采用极简同步事件驱动模型（`ExApi` + `watch_*` + `wait_update`），同时提供**全市场实时行情 / Tick / K 线**、**按交易日批量下载历史 K 线（含 `9999` 主连）**以及**本机直连任意 CTP 期货柜台交易**能力，开箱即用，无需搭建重型量化框架。

## 核心卖点

- **本地直连任意 CTP**：交易密码仅保留在本地，通过 `CtpAccount` 直连任意支持 CTP 协议的期货公司交易前置（兼容实盘生产环境与 SimNow 等测评/仿真前置），实时同步账户资金、持仓、委托与成交回报。
- **自带全市场实时行情、历史 K 线与 9999 主连**：内置全市场期货与期权实时盘口（`watch_quote`）、逐笔成交（`watch_tick`），以及期货合约与 `9999` 主力连续合约的实时/历史 K 线（覆盖 `1m`、`5m`、`10m`、`15m`、`30m`、`1h`、`4h`、`1d`、`1w`、`mn` 全部 10 个周期），支持 `pandas.DataFrame` 批量下载与 CSV 一键导出。
- **轻量 Python SDK**：基于 `ExApi` 统一入口，上下文管理器自动回收资源，几行 Python 代码即可完成历史数据回测导出、实时盯盘监控与 CTP 实盘/仿真对接。

## 规格与环境要求

| 项目 | 说明 |
| --- | --- |
| **Python 版本** | 64 位 CPython `3.12` – `3.15`（预编译二进制 wheel，不支持 32 位或源码编译） |
| **支持平台** | Windows `x86_64`、Linux `x86_64`、macOS Apple Silicon `arm64` |
| **行情覆盖** | 期货合约、期权合约及 `9999` 主连实时盘口（`watch_quote`）与逐笔成交（`watch_tick`） |
| **K 线周期** | `1m`、`5m`、`10m`、`15m`、`30m`、`1h`、`4h`、`1d`、`1w`、`mn`（支持期货及 `9999` 主连） |
| **交易接入** | 本地直连任意 CTP 交易前置（`CtpAccount`，支持生产与测评/仿真前置） |
| **试用政策** | 访问 [skyzhi.com](https://skyzhi.com) 首次登录免费获赠 **15 天完整专业版体验**（无自动续费） |

## 安装

```bash
pip install exsdk
```

安装完成后，前往 [skyzhi.com](https://skyzhi.com) 个人中心获取 SDK Token。

## 快速上手

### 1. 批量拉取期货与 9999 主连历史 K 线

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

### 2. 订阅期货实时行情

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

### 3. 本地直连 CTP 查询资金与持仓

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

> 连接测评或仿真 CTP 前置时，在 `CtpAccount(...)` 中传入 `is_production_mode=False`。

## 核心 API 速查

| 功能分类 | 接口签名 | 说明 |
| --- | --- | --- |
| **入口与账户** | `ExApi(token, account=None)` / `CtpAccount(...)` | 初始化行情或行情+CTP 交易会话，推荐使用 `with` 上下文管理 |
| **合约查询** | `api.query_symbols(ins_class, exchange_id=None, product_id=None, is_main=None)` | 查询期货（`FUTURE`）、期权（`OPTION`）或主连（`CONT`）合约列表 |
| **合约详情与换月** | `api.query_symbol_info(symbol)` / `api.query_cont_history(symbol, start=None, end=None, limit=100)` | 查询合约基础信息与 `9999` 主连历史换月记录 |
| **实时行情与 Tick** | `api.watch_quote(symbol)` / `api.watch_tick(symbol)` | 订阅实时盘口（含 `last_price`、`bids`、`asks`）与逐笔成交 Tick |
| **实时 K 线窗口** | `api.watch_kline(symbol, period, data_length=200)` | 订阅滚动 K 线窗口，返回 `Watch[pandas.DataFrame]` |
| **历史 K 线下载** | `api.tools.download_kline_data(symbol, period, start, end, limit=10000)` | 按交易日（`YYYYMMDD`）批量拉取历史 K 线 `DataFrame` |
| **CTP 状态与数据** | `api.trading_status()` / `watch_account()` / `watch_position()` / `watch_order()` / `watch_trade()` | 跟踪连接同步状态（`READY` 后可下单）并实时读取资金、持仓、委托与成交 |
| **下单与撤单** | `api.insert_order(symbol, direction, offset, volume, limit_price)` / `api.cancel_order(order_id)` | 提交限价单与撤单请求，返回 `list[TradingResult]` |
| **事件驱动** | `api.wait_update(deadline=None)` / `watch.is_changing(key=None)` / `watch.data()` | 阻塞等待数据更新并判断字段变化 |

## 可运行示例脚本

仓库 [`examples/`](examples/) 目录提供 3 个开箱即用的完整 Python 脚本：

| 脚本文件 | 适用场景 | 核心接口 |
| --- | --- | --- |
| [`examples/export_history_csv.py`](examples/export_history_csv.py) | 批量分页拉取多个期货及 `9999` 主连历史 K 线并导出 CSV | `api.tools.download_kline_data` |
| [`examples/quote_breakout_monitor.py`](examples/quote_breakout_monitor.py) | 实时行情订阅与价格上下轨突破监控提醒 | `api.watch_quote`、`api.wait_update` |
| [`examples/ctp_account_positions.py`](examples/ctp_account_positions.py) | 本地直连 SimNow / CTP 交易前置查询账户资金与持仓明细 | `CtpAccount`、`api.watch_account`、`api.watch_position` |

## 常见问题（FAQ）

**exsdk 支持哪些期货公司？本地直连 CTP 安全吗？**
支持任意提供标准 CTP 交易前置的期货公司（包括实盘生产前置及 SimNow 等测评/仿真前置）。CTP 账号、交易密码、AppID 与 AuthCode 均仅在本地使用，由本机直连期货公司柜台。

**9999 主连历史 K 线采用什么拼接方式？期权支持 K 线吗？**
`9999` 主连覆盖全部 10 个 K 线周期，采用不复权、保留换月价差方式，周线与月线跨换月由主连日线聚合；换月记录可通过 `api.query_cont_history()` 查询。期权合约当前支持实时盘口（`watch_quote`）与逐笔成交（`watch_tick`），暂不支持 `watch_kline` 与 `download_kline_data`。

**`ExApi` 可以在 `asyncio` 协程中直接调用吗？**
不支持在运行中的 `asyncio` 事件循环内直接调用 `ExApi`（可能抛出 `RuntimeError`），且 `ExApi` 须在创建它的同一线程中操作。建议在同步线程中配合 `with ExApi(...) as api:` 与 `api.wait_update()` 使用。

**如何面向 AI 编程助手或 LLM 快速查阅完整接口？**
官方文档提供单文件完整 Markdown 参考文档 [full.md](https://skyzhi.com/docs/full.md) 与 [用 AI 编写策略指南](https://skyzhi.com/docs/ai-workflow)，可直接提供给 AI 编程工具精准生成策略代码。

## 官方资源与社区反馈

- **官网与在线文档**：[天至科技 / 易行量化官网（https://skyzhi.com）](https://skyzhi.com) — 首次登录享 **15 天专业版体验**
- **完整文档直达**：[快速开始](https://skyzhi.com/docs/quickstart) · [实时行情](https://skyzhi.com/docs/quotes) · [历史 K 线下载](https://skyzhi.com/docs/history) · [CTP 账户与交易](https://skyzhi.com/docs/trading) · [完整 API 参考](https://skyzhi.com/docs/api-reference) · [LLM 完整文档（full.md）](https://skyzhi.com/docs/full.md)
- **问题反馈与建议**：[GitHub Issues（https://github.com/skyzhi-tech/exsdk/issues）](https://github.com/skyzhi-tech/exsdk/issues)
