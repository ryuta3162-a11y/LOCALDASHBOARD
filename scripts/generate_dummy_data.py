"""ダミーCSV (data/dummy_data.csv) を生成するスクリプト.

本番では MotionBoard が同じ列構成 (date, user_id, status) のCSVを
data/ 配下に配置する想定. 開発・テスト用にこのスクリプトを使う.

実行例:
    python scripts/generate_dummy_data.py
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

# 出力先 (リポジトリルート/data/dummy_data.csv)
ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT_DIR / "data" / "dummy_data.csv"

# 直近 180 日分のダミーデータを作る
DAYS = 180
END_DATE = date.today()
START_DATE = END_DATE - timedelta(days=DAYS - 1)

# 1日あたり 入会5-25件 / 退会2-15件 程度をランダム生成
JOIN_RANGE = (5, 25)
LEAVE_RANGE = (2, 15)


def main() -> None:
    random.seed(42)  # 再現性のために固定
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    next_user_id = 100000
    rows: list[tuple[str, str, str]] = []

    for i in range(DAYS):
        d = START_DATE + timedelta(days=i)
        n_join = random.randint(*JOIN_RANGE)
        n_leave = random.randint(*LEAVE_RANGE)

        for _ in range(n_join):
            rows.append((d.isoformat(), f"U{next_user_id:07d}", "入会"))
            next_user_id += 1
        for _ in range(n_leave):
            # 退会は既存ユーザーのIDをランダムに付与 (集計には使わないがリアル感のため)
            uid = random.randint(100000, next_user_id - 1) if next_user_id > 100000 else 100000
            rows.append((d.isoformat(), f"U{uid:07d}", "退会"))

    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "user_id", "status"])
        writer.writerows(rows)

    print(f"[OK] Wrote {len(rows):,} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
