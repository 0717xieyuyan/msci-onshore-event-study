"""用市场模型计算事件研究 CAR，并输出事前趋势、时点安慰剂和北向持股变化。

仅依赖 Python 标准库。输入为 data/mock 下的模拟 CSV；换成真实数据时，
保持 docs/数据替换说明.md 中的字段名和日期格式即可。
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOCK = ROOT / "data" / "mock"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

EVENT_WINDOWS = [
    ("[-1,1]", -1, 1),
    ("[-5,5]", -5, 5),
    ("[-10,10]", -10, 10),
]
PRE_WINDOWS = [
    ("[-60,-11]", -60, -11),
    ("[-250,-11]", -250, -11),
]
PLACEBO_WINDOW = ("placebo[-5,5]", -5, 5)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else float("nan")


def sample_sd(values: list[float]) -> float:
    if len(values) < 2:
        return float("nan")
    m = mean(values)
    return math.sqrt(sum((x - m) ** 2 for x in values) / (len(values) - 1))


def ols(xs: list[float], ys: list[float]) -> tuple[float, float]:
    """返回 alpha, beta；y = alpha + beta*x。"""
    if len(xs) < 2:
        raise ValueError("OLS 需要至少两个观测")
    mx, my = mean(xs), mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise ZeroDivisionError("市场收益没有变异，无法估计 beta")
    beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    alpha = my - beta * mx
    return alpha, beta


def car_in_window(
    rows: list[tuple[str, float, float]],
    event_idx: int,
    alpha: float,
    beta: float,
    start: int,
    end: int,
) -> tuple[float | None, int]:
    lo, hi = event_idx + start, event_idx + end
    if lo < 0 or hi >= len(rows):
        return None, 0

    car = 0.0
    n = 0
    for j in range(lo, hi + 1):
        _, ret, mkt = rows[j]
        car += ret - (alpha + beta * mkt)
        n += 1
    return car, n


def summarize(rows: list[dict], group_fields: list[str]) -> list[dict]:
    groups: dict[tuple, list[float]] = defaultdict(list)
    for r in rows:
        if r.get("car") in (None, ""):
            continue
        key = tuple(r[k] for k in group_fields)
        groups[key].append(float(r["car"]))

    out = []
    for key, values in sorted(groups.items()):
        m = mean(values)
        sd = sample_sd(values)
        t_stat = m / (sd / math.sqrt(len(values))) if sd and not math.isnan(sd) else float("nan")
        item = dict(zip(group_fields, key))
        item.update({
            "n": len(values),
            "mean_car": f"{m:.8f}",
            "mean_car_pct": f"{100 * m:.4f}",
            "sd_car": f"{sd:.8f}" if not math.isnan(sd) else "",
            "t_stat": f"{t_stat:.4f}" if not math.isnan(t_stat) else "",
        })
        out.append(item)
    return out


def main() -> None:
    events = read_csv(MOCK / "events.csv")
    returns_rows = read_csv(MOCK / "daily_returns.csv")
    north_rows = read_csv(MOCK / "northbound_holdings.csv")

    returns: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for r in returns_rows:
        returns[r["stock_code"]].append((
            r["date"], float(r["ret"]), float(r["market_ret"]),
        ))
    for code in returns:
        returns[code].sort(key=lambda x: x[0])

    stock_car_rows: list[dict] = []
    skipped = 0

    for ev in events:
        if ev["action"] not in ("add", "delete"):
            continue
        code = ev["stock_code"]
        rows = returns.get(code, [])
        dates = [x[0] for x in rows]
        if ev["event_date"] not in dates:
            skipped += 1
            continue
        event_idx = dates.index(ev["event_date"])

        est_lo, est_hi = event_idx - 210, event_idx - 10
        est_rows = rows[max(0, est_lo):est_hi]
        if len(est_rows) < 120:
            skipped += 1
            continue

        xs = [x[2] for x in est_rows]
        ys = [x[1] for x in est_rows]
        alpha, beta = ols(xs, ys)

        def add_row(analysis_type, window, start, end, car, n_obs, note=""):
            stock_car_rows.append({
                "event_batch": ev["event_batch"],
                "event_date": ev["event_date"],
                "stock_code": code,
                "action": ev["action"],
                "analysis_type": analysis_type,
                "window": window,
                "window_start": start,
                "window_end": end,
                "n_obs": n_obs,
                "car": f"{car:.8f}" if car is not None else "",
                "car_pct": f"{100 * car:.4f}" if car is not None else "",
                "alpha": f"{alpha:.8f}",
                "beta": f"{beta:.6f}",
                "est_n": len(est_rows),
                "note": note,
            })

        for window, start, end in EVENT_WINDOWS:
            car, n = car_in_window(rows, event_idx, alpha, beta, start, end)
            add_row("event", window, start, end, car, n)

        for window, start, end in PRE_WINDOWS:
            car, n = car_in_window(rows, event_idx, alpha, beta, start, end)
            add_row("pretrend", window, start, end, car, n,
                    "使用[-210,-11]估计的参数；长窗口前段属于样本外预测")

        pseudo_idx = event_idx - 30
        car, n = car_in_window(rows, pseudo_idx, alpha, beta, -5, 5)
        add_row("placebo", PLACEBO_WINDOW[0], -5, 5, car, n,
                "安慰剂事件日为真实事件日前30个交易日")

    car_fields = [
        "event_batch", "event_date", "stock_code", "action", "analysis_type",
        "window", "window_start", "window_end", "n_obs", "car", "car_pct",
        "alpha", "beta", "est_n", "note",
    ]
    write_csv(RESULTS / "car_by_stock.csv", car_fields, stock_car_rows)

    summary = summarize(
        stock_car_rows,
        ["event_batch", "action", "analysis_type", "window"],
    )
    summary_fields = [
        "event_batch", "action", "analysis_type", "window", "n",
        "mean_car", "mean_car_pct", "sd_car", "t_stat",
    ]
    write_csv(RESULTS / "car_summary.csv", summary_fields, summary)

    # 北向持股：事件前 10 个交易日和事件后 10 个交易日的平均持股比例。
    event_dates = {
        ev["event_batch"]: ev["event_date"]
        for ev in events if ev["action"] in ("add", "delete")
    }
    north_by_stock: dict[tuple, list[dict]] = defaultdict(list)
    for r in north_rows:
        north_by_stock[(r["event_batch"], r["stock_code"])].append(r)

    north_stock_rows = []
    for (batch, code), rows in north_by_stock.items():
        rows.sort(key=lambda x: x["date"])
        dates = [x["date"] for x in rows]
        event_date = event_dates[batch]
        event_idx = dates.index(event_date)

        # 事件前 10 个交易日为 [-10,-1]，事件窗为 [0,10]（含事件日）。
        pre = rows[max(0, event_idx - 10):event_idx]
        post = rows[event_idx:event_idx + 11]
        pre_ratio = mean([float(x["hold_ratio"]) for x in pre])
        post_ratio = mean([float(x["hold_ratio"]) for x in post])
        action = rows[0]["action"]
        is_event = int(rows[0]["is_event_stock"])
        north_stock_rows.append({
            "event_batch": batch,
            "stock_code": code,
            "action": action,
            "is_event_stock": is_event,
            "pre_mean_ratio": f"{pre_ratio:.8f}",
            "post_mean_ratio": f"{post_ratio:.8f}",
            "change_ratio": f"{post_ratio - pre_ratio:.8f}",
        })

    north_fields = [
        "event_batch", "stock_code", "action", "is_event_stock",
        "pre_mean_ratio", "post_mean_ratio", "change_ratio",
    ]
    write_csv(RESULTS / "northbound_by_stock.csv", north_fields, north_stock_rows)

    north_summary = []
    for batch in sorted({r["event_batch"] for r in north_stock_rows}):
        for is_event in (1, 0):
            subset = [r for r in north_stock_rows
                      if r["event_batch"] == batch and int(r["is_event_stock"]) == is_event]
            if not subset:
                continue
            north_summary.append({
                "scope": batch,
                "group": "event_stock" if is_event else "matched_control",
                "n_stocks": len(subset),
                "mean_pre_ratio": f"{mean([float(r['pre_mean_ratio']) for r in subset]):.8f}",
                "mean_post_ratio": f"{mean([float(r['post_mean_ratio']) for r in subset]):.8f}",
                "mean_change_ratio": f"{mean([float(r['change_ratio']) for r in subset]):.8f}",
            })

    for is_event in (1, 0):
        subset = [r for r in north_stock_rows if int(r["is_event_stock"]) == is_event]
        north_summary.append({
            "scope": "all_batches",
            "group": "event_stock" if is_event else "matched_control",
            "n_stocks": len(subset),
            "mean_pre_ratio": f"{mean([float(r['pre_mean_ratio']) for r in subset]):.8f}",
            "mean_post_ratio": f"{mean([float(r['post_mean_ratio']) for r in subset]):.8f}",
            "mean_change_ratio": f"{mean([float(r['change_ratio']) for r in subset]):.8f}",
        })

    event_change = [r for r in north_summary
                    if r["scope"] == "all_batches" and r["group"] == "event_stock"][0]
    control_change = [r for r in north_summary
                      if r["scope"] == "all_batches" and r["group"] == "matched_control"][0]
    north_summary.append({
        "scope": "all_batches",
        "group": "event_minus_control_change",
        "n_stocks": "",
        "mean_pre_ratio": "",
        "mean_post_ratio": "",
        "mean_change_ratio": f"{float(event_change['mean_change_ratio']) - float(control_change['mean_change_ratio']):.8f}",
    })

    write_csv(
        RESULTS / "northbound_summary.csv",
        ["scope", "group", "n_stocks", "mean_pre_ratio",
         "mean_post_ratio", "mean_change_ratio"],
        north_summary,
    )

    print(f"stock_car_rows={len(stock_car_rows)}, skipped={skipped}")
    print(f"summary_rows={len(summary)}")
    print(f"north_stock_rows={len(north_stock_rows)}")
    print(f"output_dir={RESULTS}")


if __name__ == "__main__":
    main()
