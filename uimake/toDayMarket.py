import json
import os

import numpy as np
import pandas as pd


def min_max_score(value, series):
    series = series.replace([np.inf, -np.inf], np.nan).dropna()
    if series.empty:
        return 0
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return 50
    return int(((value - min_val) / (max_val - min_val)) * 100)


def update_market_dashboard(csv_filename, output_filename="ui_indicators_realtime.json"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, csv_filename)
    json_path = os.path.join(base_dir, output_filename)
    js_path = os.path.join(base_dir, "ui_indicators_realtime.js")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)
    required_cols = {"date", "max_amount", "min_amount", "mean"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"Missing columns: {required_cols - set(df.columns)}")

    df["max_amount"] = pd.to_numeric(df["max_amount"], errors="coerce")
    df["min_amount"] = pd.to_numeric(df["min_amount"], errors="coerce")
    df["mean"] = pd.to_numeric(df["mean"], errors="coerce")

    latest = df.iloc[-1]

    spread_series = df["max_amount"] - df["min_amount"]
    premium_series = df["max_amount"] / df["mean"].replace(0, np.nan)
    mean_series = df["mean"]

    spread = latest["max_amount"] - latest["min_amount"]
    premium_ratio = latest["max_amount"] / latest["mean"] if latest["mean"] else 0
    mean_price = latest["mean"]

    mean_score = max(20, min_max_score(mean_price, mean_series))

    realtime_json = {
        "date": str(latest["date"]),
        "indicators": {
            "spread": {
                "display_value": f"{int(spread):,}원",
                "bar_score": min_max_score(spread, spread_series),
            },
            "premium": {
                "display_value": f"{premium_ratio:.2f}x",
                "bar_score": min_max_score(premium_ratio, premium_series),
            },
            "mean_price": {
                "display_value": f"{int(mean_price):,}원",
                "bar_score": mean_score,
            },
        },
        "comment": f"{latest['date']} 기준 시장 지표를 분석 중입니다.",
    }

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(realtime_json, f, indent=2, ensure_ascii=False)

    with open(js_path, "w", encoding="utf-8") as f:
        payload = json.dumps(realtime_json, ensure_ascii=False)
        f.write(f"window.uiIndicatorsRealtime = {payload};\n")


if __name__ == "__main__":
    update_market_dashboard("26_Q1freesia_sol.csv")
