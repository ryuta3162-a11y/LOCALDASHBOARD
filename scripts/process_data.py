"""CSV (date, user_id, status) を集計してフロント用 JSON を書き出す.

入力:  data/dummy_data.csv
出力:  public/data/dashboard_data.json

集計内容:
    - 日次  : 入会数 / 退会数 / 純増数
    - 月次  : 入会数 / 退会数 / 純増数
    - サマリ: 合計入会 / 合計退会 / 合計純増 / 最新日 など
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_CSV = ROOT_DIR / "data" / "dummy_data.csv"
OUTPUT_JSON = ROOT_DIR / "public" / "data" / "dashboard_data.json"

STATUS_JOIN = "入会"
STATUS_LEAVE = "退会"


def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"入力CSVが見つかりません: {path}\n"
            "scripts/generate_dummy_data.py を実行するか、MotionBoardのCSVを配置してください。"
        )

    df = pd.read_csv(path, dtype={"user_id": str, "status": str})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "status"]).copy()

    valid_statuses = {STATUS_JOIN, STATUS_LEAVE}
    df = df[df["status"].isin(valid_statuses)].copy()
    return df


def aggregate(df: pd.DataFrame, freq: str, label_fmt: str) -> dict:
    """指定の頻度 (D=日次 / MS=月次) で集計し chart.js 用の dict を返す."""
    grouped = (
        df.groupby([pd.Grouper(key="date", freq=freq), "status"])
        .size()
        .unstack(fill_value=0)
    )

    for col in (STATUS_JOIN, STATUS_LEAVE):
        if col not in grouped.columns:
            grouped[col] = 0

    grouped = grouped.sort_index()
    grouped["net"] = grouped[STATUS_JOIN] - grouped[STATUS_LEAVE]

    return {
        "labels": [d.strftime(label_fmt) for d in grouped.index],
        "join": grouped[STATUS_JOIN].astype(int).tolist(),
        "leave": grouped[STATUS_LEAVE].astype(int).tolist(),
        "net": grouped["net"].astype(int).tolist(),
    }


def build_summary(df: pd.DataFrame, daily: dict) -> dict:
    total_join = int(sum(daily["join"]))
    total_leave = int(sum(daily["leave"]))
    latest_date = df["date"].max()

    # 直近日の数値
    if daily["labels"]:
        latest_join = daily["join"][-1]
        latest_leave = daily["leave"][-1]
        latest_net = daily["net"][-1]
    else:
        latest_join = latest_leave = latest_net = 0

    return {
        "total_join": total_join,
        "total_leave": total_leave,
        "total_net": total_join - total_leave,
        "latest_date": latest_date.strftime("%Y-%m-%d") if pd.notna(latest_date) else None,
        "latest_join": int(latest_join),
        "latest_leave": int(latest_leave),
        "latest_net": int(latest_net),
        "record_count": int(len(df)),
    }


def main() -> None:
    df = load_csv(INPUT_CSV)
    print(f"[INFO] Loaded {len(df):,} rows from {INPUT_CSV}")

    daily = aggregate(df, freq="D", label_fmt="%Y-%m-%d")
    monthly = aggregate(df, freq="MS", label_fmt="%Y-%m")
    summary = build_summary(df, daily)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "summary": summary,
        "daily": daily,
        "monthly": monthly,
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"[OK] Wrote {OUTPUT_JSON}")
    print(
        f"     summary: join={summary['total_join']}, "
        f"leave={summary['total_leave']}, net={summary['total_net']}, "
        f"latest_date={summary['latest_date']}"
    )


if __name__ == "__main__":
    main()
