[한국어](README.md) | **日本語** | [English](README.en.md)

# 🎬 韓国の興行収入データの収集・分析（Cine21 × KOBIS）

韓国の映画メディアCine21のWebスクレイピングで興行ランキングTop10と評論家の20字評を集め、韓国映画振興委員会のKOBISオープンAPIで直近28日間の日別興行データを収集し、あわせて分析したプロジェクトです。

- **収集時点**: 2026-12-04（KOBISの期間 2026-11-06 〜 2026-12-03）
- **分析**: EDA（Q1〜Q4）、20字評のテキスト分析、日別観客数の時系列分析

## フォルダ構成

```
.
├── data/                       # 収集したCSV（ノートブック3章からこのファイルを読んで分析）
│   ├── cine21_movies.csv       # Cine21 Top10 + 詳細情報
│   ├── cine21_reviews.csv      # 評論家の評価・20字評（26件）
│   ├── kobis_daily.csv         # KOBIS 日別興行ランキング（28日 × Top10）
│   ├── kobis_nation_daily.csv  # 韓国映画/外国映画別の日別観客数・売上
│   └── kobis_movie_info.csv    # 期間内の映画39本の詳細情報
├── notebooks/
│   └── boxoffice_analysis.ipynb  # 収集 → EDA → テキスト → 時系列 → 結論（実行結果を含む）
├── src/                        # 収集コードをスクリプトとして整理したもの
│   ├── config.py               # パス・設定、.envからKOBISキーを読み込む
│   ├── cine21.py               # Cine21のスクレイピング
│   ├── kobis.py                # KOBIS APIの呼び出し
│   └── collect.py              # 実行: python -m src.collect
├── .env.example                # APIキー入力用のテンプレート（実際のキーは.envに。GitHubには上げない）
├── .gitignore
└── requirements.txt
```

## 実行方法

```bash
# 1) パッケージのインストール
pip install -r requirements.txt

# 2) APIキーの設定: .env.exampleをコピーして.envを作り、実際のキーを入力
cp .env.example .env
#    .env の中で KOBIS_KEY=発行された認証キー

# 3) （任意）データを新たに収集 → data/ のCSVを上書き
python -m src.collect               # 全て
python -m src.collect --only cine21 # Cine21のみ
python -m src.collect --only kobis  # KOBISのみ

# 4) 分析ノートブックの実行
jupyter notebook notebooks/boxoffice_analysis.ipynb
```

> `data/` に収集結果がすでに入っているので、キーがなくてもノートブックの**3章（EDA）から**すぐに実行できます。
> KOBIS認証キーは[KOBISオープンAPI](https://www.kobis.or.kr/kobisopenapi/homepg/main/main.do)で発行できます。

## 収集方法

| ソース | 方法 | 内容 |
|---|---|---|
| Cine21 | `requests` + `BeautifulSoup` | トップページの興行Top10 → 各詳細ページのジャンル・レーティング・上映時間・国・監督、評論家/観客の評価、評論家の20字評 |
| KOBIS | オープンAPI（JSON） | 日別興行ランキング28日分、国籍（韓国/外国）別の興行データ、映画の詳細情報 — 計123回の呼び出し |

クローリングのマナー: `robots.txt` の確認、User-Agentの指定、リクエスト間隔1秒（APIは0.3秒）、リトライは最大2回。

## 主な結果

| 問い | 結果 |
|---|---|
| **Q1.** 上位作品の特徴 | Cine21 Top10で最も多いジャンルはアニメーション（4本）だが、28日間の観客シェア1位はミステリー（39.3%） → 「多く公開されるジャンル」と「観客が集まるジャンル」は違う |
| **Q2.** 評論家の評価と興行 | スピアマン ρ = −0.54（n=7）。再上映作・ロングラン作の影響が大きく、傾向としてのみ解釈 |
| **Q3.** スクリーン数と興行 | スクリーン数と観客数の対数相関 r = 0.62。1位作品がTop10観客の平均35%を占める。上映1回あたりの観客数はライブ公演映像（イム・ヨンウン）が最も多い |
| **Q4.** 韓国映画 vs 外国映画 | 韓国映画のシェアは平均44.6%（18.1% 〜 66.5%）。11/18の『폭설』（韓国映画）公開後に逆転 |
| テキスト | TF-IDFで作品ごとの特徴的なキーワードを抽出（例: ちいかわ → 殺伐・ダーク・童話） |
| 時系列 | 週末の観客は平日の2.6倍。SARIMA（MAPE 26.6%）より「前週の同じ曜日」の基準（19.7%）のほうが正確 |

## 限界

- Cine21 Top10は一時点のスナップショットで、サンプルが10本のため、相関分析は傾向の確認にとどまります。
- Cine21のトップページに表示される最初の数値（`daily_audience`）はKOBISの日別観客数よりはるかに大きく、**週間観客数と推定**されます。分析には累計観客数を使いました。
- Q2の経過日数の補正では、再上映作が元の公開日を基準に計算されるため歪みがあります（例: エターナル・サンシャイン）。
- KOBISの日別興行データはTop10のみの提供のため、合計観客数は市場全体ではなく上位10本の合計です。
- 28日間の時系列は週のパターンを4回しか観測していないため、予測の不確実性が大きいです。
- サイトの構造が変わった場合は、スクレイピングのセレクタを再確認する必要があります。

## データの出典

- [Cine21](https://www.cine21.com)
- [韓国映画振興委員会 KOBISオープンAPI](https://www.kobis.or.kr/kobisopenapi/homepg/main/main.do)
