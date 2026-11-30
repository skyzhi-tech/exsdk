"""实时行情订阅与简单价格突破监控。

运行前设置环境变量:
    EXSDK_TOKEN: 从 https://skyzhi.com 个人中心获取的 SDK Token
"""

import math
import os
import time

from exsdk import ExApi

SYMBOL = "SHFE.au9999"
UPPER_PRICE = 600.0  # 上破提醒价，按实际合约价格调整
LOWER_PRICE = 580.0  # 下破提醒价，按实际合约价格调整


def main() -> None:
    token = os.environ["EXSDK_TOKEN"]
    state = "INSIDE"

    with ExApi(token=token) as api:
        quote = api.watch_quote(SYMBOL)
        print(f"监控 {SYMBOL} | 上破 >= {UPPER_PRICE} | 下破 <= {LOWER_PRICE}（Ctrl+C 退出）")

        try:
            while True:
                if not api.wait_update(deadline=time.time() + 10):
                    continue
                if not quote.is_changing(["timestamp", "last_price"]):
                    continue

                q = quote.data()
                if q.timestamp <= 0 or not math.isfinite(q.last_price):
                    continue

                bid1 = q.bids[0] if q.bids else None
                ask1 = q.asks[0] if q.asks else None

                if q.last_price >= UPPER_PRICE:
                    if state != "ABOVE":
                        print(f"[上破] {q.symbol} 最新价={q.last_price} 买一={bid1} 卖一={ask1}")
                        state = "ABOVE"
                elif q.last_price <= LOWER_PRICE:
                    if state != "BELOW":
                        print(f"[下破] {q.symbol} 最新价={q.last_price} 买一={bid1} 卖一={ask1}")
                        state = "BELOW"
                else:
                    state = "INSIDE"
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
