"""本地直连 SimNow / CTP 交易前置查询资金与持仓。

运行前设置环境变量:
    EXSDK_TOKEN:         从 https://skyzhi.com 个人中心获取的 SDK Token
    CTP_BROKER_ID:       期货公司代码（BrokerID）
    CTP_USER_ID:         资金账号（须与个人中心绑定账号一致）
    CTP_PASSWORD:        交易密码
    CTP_FRONT_URL:       CTP 交易前置地址，格式 tcp://host:port
    CTP_APP_ID:          客户端 AppID
    CTP_AUTH_CODE:       客户端 AuthCode
    CTP_PRODUCTION_MODE: 可选，默认 true；连接测评或仿真前置可设为 false
"""

import os
import time

from exsdk import CtpAccount, ExApi


def parse_bool_env(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in {"0", "false", "no", "off"}


def main() -> None:
    token = os.environ["EXSDK_TOKEN"]
    account = CtpAccount(
        broker_id=os.environ["CTP_BROKER_ID"],
        user_id=os.environ["CTP_USER_ID"],
        password=os.environ["CTP_PASSWORD"],
        front_url=os.environ["CTP_FRONT_URL"],
        app_id=os.environ["CTP_APP_ID"],
        auth_code=os.environ["CTP_AUTH_CODE"],
        is_production_mode=parse_bool_env("CTP_PRODUCTION_MODE", default=True),
    )

    with ExApi(token=token, account=account) as api:
        funds = api.watch_account()
        positions = api.watch_position()

        while True:
            status = api.trading_status()
            if status == "READY":
                break
            if status == "ERROR":
                raise RuntimeError("CTP 连接或认证异常，请检查前置地址、账号与认证配置")
            api.wait_update(deadline=time.time() + 10)

        acc = funds.data()
        print(
            f"账号={acc.account_id} 交易日={acc.trading_day} "
            f"权益={acc.balance} 可用={acc.available} "
            f"保证金={acc.margin} 冻结保证金={acc.frozen_margin} "
            f"持仓盈亏={acc.position_profit} 平仓盈亏={acc.close_profit} "
            f"手续费={acc.commission}"
        )

        active_positions = [
            pos
            for pos in positions.data().values()
            if (pos.pos_long or 0) > 0 or (pos.pos_short or 0) > 0
        ]
        if not active_positions:
            print("当前无持仓")
            return

        for pos in active_positions:
            print(
                f"{pos.symbol} | "
                f"多头={pos.pos_long}（今仓={pos.pos_long_today}, 可平={pos.available_long}） | "
                f"空头={pos.pos_short}（今仓={pos.pos_short_today}, 可平={pos.available_short}）"
            )


if __name__ == "__main__":
    main()
