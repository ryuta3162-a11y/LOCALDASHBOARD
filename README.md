# LOCAL DASHBOARD

MotionBoard が日次出力するCSVから、入会・退会・純増のKPIを **完全自動更新** で可視化するダッシュボードです。

- **データ処理**: Python (pandas)
- **フロントエンド**: 静的HTML / Vanilla JS / Tailwind CSS (CDN) / Chart.js (CDN)
- **自動化・配信**: GitHub Actions + GitHub Pages
- **Node.js は一切使いません**

---

## ディレクトリ構成

```text
.
├── .github/workflows/main.yml   # 毎日06:00 JST 実行 + GitHub Pages デプロイ
├── data/
│   └── dummy_data.csv           # 入力CSV (date, user_id, status)
├── scripts/
│   ├── generate_dummy_data.py   # ダミーCSV生成
│   └── process_data.py          # CSV → JSON 集計
├── public/                      # GitHub Pages に公開する静的ファイル
│   ├── index.html
│   ├── app.js
│   └── data/
│       └── dashboard_data.json  # process_data.py が生成
├── requirements.txt
└── README.md
```

## ローカルでの動作確認

Python 3.10+ が必要です。

```powershell
# 依存ライブラリのインストール
python -m pip install -r requirements.txt

# (初回のみ) ダミーCSVを生成
python scripts/generate_dummy_data.py

# JSONを生成
python scripts/process_data.py

# ブラウザで public/index.html を開く
#   ※ file:// から fetch するとブラウザによっては JSON 読込でCORSエラーになるため、
#     その場合は public/ 配下で簡易HTTPサーバを起動してください。
python -m http.server 8000 --directory public
# → http://localhost:8000/ にアクセス
```

## 入力CSVのフォーマット

| 列名     | 型     | 例               | 備考                |
| -------- | ------ | ---------------- | ------------------- |
| date     | 日付   | `2026-05-26`     | `YYYY-MM-DD`        |
| user_id  | 文字列 | `U0001234`       | 一意なユーザーID    |
| status   | 文字列 | `入会` / `退会`  | この2値のみ集計対象 |

## 出力JSON (`public/data/dashboard_data.json`) のスキーマ

```json
{
  "generated_at": "2026-05-26T21:00:00+00:00",
  "summary": {
    "total_join": 0,
    "total_leave": 0,
    "total_net": 0,
    "latest_date": "2026-05-26",
    "latest_join": 0,
    "latest_leave": 0,
    "latest_net": 0,
    "record_count": 0
  },
  "daily":   { "labels": [...], "join": [...], "leave": [...], "net": [...] },
  "monthly": { "labels": [...], "join": [...], "leave": [...], "net": [...] }
}
```

## 自動化フロー (GitHub Actions)

1. **トリガ**: `cron: "0 21 * * *"` (UTC) = 毎日 **06:00 JST** / `push` to main / 手動 (`workflow_dispatch`)
2. Python 環境をセットアップし、`pip install -r requirements.txt`
3. `data/dummy_data.csv` が存在しなければ `generate_dummy_data.py` で生成 (本番ではMotionBoard連携に差し替え)
4. `python scripts/process_data.py` で `public/data/dashboard_data.json` を生成
5. `public/` フォルダごと **GitHub Pages にデプロイ**

### 本番運用への差し替えポイント

`.github/workflows/main.yml` 内の **「Ensure dummy CSV exists」ステップ** を、以下のいずれかに置き換えてください。

- MotionBoard が出力したCSVを **S3 / Box / SFTP** などから `data/` に取得するステップ
- もしくは、別ジョブが日次で `data/` 配下にCSVを **commit & push** する運用にし、本ワークフローはそのCSVを読み込むだけにする

## GitHub Pages の有効化 (初回のみ)

1. リポジトリの **Settings → Pages** を開く
2. **Build and deployment → Source** を `GitHub Actions` に設定
3. `main` ブランチへ push、または Actions タブから手動実行
4. `https://<ユーザー名>.github.io/<リポジトリ名>/` で公開されます
