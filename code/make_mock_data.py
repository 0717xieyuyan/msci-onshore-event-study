"""生成小规模模拟数据，仅用于跑通目录结构和事件研究流程。

注意：这些股票代码、收益率、北向持股和日期都不是真实市场数据，
不能作为 MSCI 纳入效应的实证结果引用。真实数据请放在 data/csmar/，
并按 docs/数据替换说明.md 转换为相同字段。
"""

from __future__ import annotations

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "mock"
DATA_DIR.mkdir(parents=True, exist_ok=True)

SEED = 20261230
random.seed(SEED)

# 批次、事件日（模拟公告日）、新增数、剔除数、匹配对照数。
# 真实事件日、生效日和纳入因子以 MSCI QIRPR 与逐只名单为准。
REVIEWS = [
    ("2019-05", date(2019, 5, 15), 3, 2, 1),
    ("2019-08", date(2019, 8, 8), 3, 2, 1),
    ("2019-11", date(2019, 11, 8), 4, 3, 1),
]

START = date(2018, 6, 1)
END = date(2019, 12, 31)


def trading_days(start: date, end: date) -> list[date]:
    """只跳过周末；未处理法定节假日，模拟数据可以接受。"""
    days = []
    cur = start
    while cur <= end:
        if cur.weekday() < 5:
            days.append(cur)
        cur += timedelta(days=1)
    return days


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    days = trading_days(START, END)

    # 模拟市场收益：共同的市场因子。
    market_ret = {}
    mkt = 0.0
    for d in days:
        mkt = 0.98 * mkt + random.gauss(0.0002, 0.012)
        market_ret[d.isoformat()] = mkt

    event_rows: list[dict] = []
    return_rows: list[dict] = []
    north_rows: list[dict] = []

    code_seq = 1
    control_seq = 1

    for batch, event_day, n_add, n_delete, n_control in REVIEWS:
        event_date = event_day.isoformat()
        # 生效日仅做占位：真实生效日通常在审议公告后约两周，需按公告原文修改。
        effective_date = (event_day + timedelta(days=12)).isoformat()

        stock_specs = []
        for action, count in (("add", n_add), ("delete", n_delete)):
            for _ in range(count):
                code = f"MOCK{code_seq:04d}"
                code_seq += 1
                stock_specs.append((code, action))

        for _ in range(n_control):
            code = f"MOCKC{control_seq:03d}"
            control_seq += 1
            stock_specs.append((code, "control"))

        for code, action in stock_specs:
            name = f"模拟{action}股{code[-3:]}"
            is_event = int(action in ("add", "delete"))
            event_rows.append({
                "event_batch": batch,
                "event_date": event_date,
                "effective_date": effective_date,
                "index_name": "MSCI China A Onshore Index (mock)",
                "stock_code": code,
                "stock_name": name,
                "action": action,
                "inclusion_factor": "",
                "is_mock": "yes",
                "source_file": "MOCK_LOCAL_GENERATION",
                "source_url": "MOCK_LOCAL_GENERATION",
            })

            beta = random.uniform(0.7, 1.3)
            alpha = random.uniform(-0.0002, 0.0002)
            for d in days:
                ds = d.isoformat()
                ret = alpha + beta * market_ret[ds] + random.gauss(0.0, 0.018)
                return_rows.append({
                    "date": ds,
                    "stock_code": code,
                    "stock_name": name,
                    "ret": f"{ret:.8f}",
                    "market_ret": f"{market_ret[ds]:.8f}",
                    "is_mock": "yes",
                })

            # 北向持股：只生成事件前 60 个交易日到后 10 个交易日。
            event_idx = days.index(event_day)
            north_start = max(0, event_idx - 60)
            north_end = min(len(days) - 1, event_idx + 10)
            ratio = random.uniform(0.01, 0.08)
            float_shares = 1e8
            for j in range(north_start, north_end + 1):
                d = days[j].isoformat()
                ratio = max(0.001, min(0.20, ratio + random.gauss(0.0, 0.0006)))
                hold_shares = ratio * float_shares
                north_rows.append({
                    "date": d,
                    "event_batch": batch,
                    "stock_code": code,
                    "stock_name": name,
                    "action": action,
                    "matched_group": batch,
                    "is_event_stock": is_event,
                    "float_shares": f"{float_shares:.0f}",
                    "hold_shares": f"{hold_shares:.0f}",
                    "hold_ratio": f"{ratio:.8f}",
                    "is_mock": "yes",
                })

    write_csv(
        DATA_DIR / "events.csv",
        [
            "event_batch", "event_date", "effective_date", "index_name",
            "stock_code", "stock_name", "action", "inclusion_factor",
            "is_mock", "source_file", "source_url",
        ],
        event_rows,
    )
    write_csv(
        DATA_DIR / "daily_returns.csv",
        ["date", "stock_code", "stock_name", "ret", "market_ret", "is_mock"],
        return_rows,
    )
    write_csv(
        DATA_DIR / "northbound_holdings.csv",
        [
            "date", "event_batch", "stock_code", "stock_name", "action",
            "matched_group", "is_event_stock", "float_shares",
            "hold_shares", "hold_ratio", "is_mock",
        ],
        north_rows,
    )

    print(f"events={len(event_rows)}, returns={len(return_rows)}, northbound={len(north_rows)}")
    print(f"output_dir={DATA_DIR}")


if __name__ == "__main__":
    main()
