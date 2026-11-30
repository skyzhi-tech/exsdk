"""批量拉取期货/主连历史 K 线并导出 CSV。

运行前设置环境变量:
    EXSDK_TOKEN: 从 https://skyzhi.com 个人中心获取的 SDK Token
"""

import os
from pathlib import Path
from typing import Literal

import pandas as pd
from exsdk import ExApi

Period = Literal["1m", "5m", "10m", "15m", "30m", "1h", "4h", "1d", "1w", "mn"]

SYMBOLS = ["SHFE.au9999", "SHFE.rb9999"]
PERIOD: Period = "5m"
START = "20260901"
END = "20260930"
OUTPUT_DIR = Path("output")


def download_kline_range(
    api: ExApi,
    symbol: str,
    period: Period,
    start: str,
    end: str,
    limit: int = 10000,
) -> pd.DataFrame:
    """按交易日分页拉取完整历史 K 线并按 timestamp 去重排序。"""
    cursor = start
    pages: list[pd.DataFrame] = []

    while True:
        page = api.tools.download_kline_data(
            symbol=symbol,
            period=period,
            start=cursor,
            end=end,
            limit=limit,
        )
        pages.append(page)
        if len(page) < limit:
            break

        next_day = str(page.iloc[-1]["trading_day"])
        if next_day <= cursor:
            raise RuntimeError(f"{symbol} 单日数据量达到单次上限，无法继续分页")
        cursor = next_day

    frame = pd.concat(pages, ignore_index=True)
    if frame.empty:
        return frame
    return frame.drop_duplicates("timestamp", keep="last").sort_values(
        "timestamp", ignore_index=True
    )


def main() -> None:
    token = os.environ["EXSDK_TOKEN"]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with ExApi(token=token) as api:
        for symbol in SYMBOLS:
            frame = download_kline_range(api, symbol, PERIOD, START, END)
            if frame.empty:
                print(f"{symbol}: 指定日期范围内无数据")
                continue

            csv_path = OUTPUT_DIR / f"{symbol}_{PERIOD}_{START}_{END}.csv"
            frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
            print(f"{symbol}: 已导出 {len(frame)} 行 -> {csv_path}")


if __name__ == "__main__":
    main()
