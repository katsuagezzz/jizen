# CLAUDE.md — jizen（実習Ⅰ Ⅱ 2D 資料サイト）

志村ゼミ「実習Ⅰ Ⅱ 2D」（インターン事前学習）の学生向けHTML資料を https://jizen.pages.dev で公開するリポジトリ。
セットアップとビルドの仕組みは `README.md` を参照。

## 作業の基本ルール

- 作業ブランチで編集 → コミット → push → `main` 向けにPRを作成する。
- **マージは、ユーザーが「マージして」と明示したときだけ**行う。PRを作ったら「マージする場合はお知らせください」で止める。
- マージ後は作業ブランチを `main` に合わせ直す（`git fetch origin main && git checkout -B <作業ブランチ> origin/main && git push --force-with-lease`）。
- `main` へのマージで GitHub Actions（`.github/workflows/deploy.yml`）が `scripts/build_site.py` を実行し、Cloudflare Pages にデプロイされる（通常数十秒）。反映はワークフローの実行結果で確認する。
- コミットに個人情報・秘密情報（メールアドレス、Zoomのリンクやパスコードなど）を入れない。

## ファイル構成と命名

- 資料：`public/materials/jizen_day{N}.html`
- 講義のまとめ（講義メモ）：`public/materials/jizen_day{N}_summary.html`
- 補足資料（ユーザーから受け取ったHTMLなど）：`public/materials/jizen_day{N}_{内容}.html`（例：`jizen_day10_nomad.html`）。`<title>` を `Day{N} 本題 - 副題` に直し、一覧へ戻るリンクと本資料へのリンクを付ける
- 画像：`public/materials/img/day{N}_*.jpg|png`（ページからは `/materials/img/...` のルート絶対パスで参照）
- 一覧ページ（トップ）は `build_site.py` が自動生成する。カードは各ページの `<title>` から作られ、新しい順（タイトルの Day 番号が大きい順、同じ Day ではまとめが先）に並ぶ。カードの色は Day ごとに決まり、同じ Day の資料・補足資料・まとめは同じ色（まとめは同系色の薄い色）。絵文字は古い順の位置で決まる。
  - `<title>` は `Day{N} 本題 - 副題` の形にする（「Day{N}」がバッジ、「副題」がラベルになる）。
  - まとめページは `Day{N} 講義のまとめ - 内容をつないだ副題`。
- Day6以降は講義のDayとファイル名の番号を一致させる。Day5以前は配布済みURLを残すため旧名のまま：

| Day | 資料 | まとめ |
|---|---|---|
| Day2 | `jizen_day2.html` | `jizen_day2_summary.html` |
| Day3 | `jizen_day3.html` | — |
| Day4 | `jizen_day3_success.html` | `jizen_day3_success_summary.html` |
| Day5 | `jizen_day4.html` | `jizen_day4_summary.html` |
| Day6以降 | `jizen_day{N}.html` | `jizen_day{N}_summary.html` |

- URLを変えたときは `public/_redirects` に旧URL → 新URLの301転送を書く。

## Day資料の作り方

### 内容・文体
- 情緒的な文言、ポエム的なタイトル（「あなたは〜」など）は使わない。見出しは内容をそのまま表す。
- グラフ・図・イラストを使い、説明文は短く、箇条書き中心。
- ユーザーが「そのまま表示して」と指定した文章（プロンプトなど）は一字一句変えずに全文表示する（枠内スクロールにしない）。プロンプトにはコピーボタンを付ける。
- 数値・事実は Web で確認し、ページ末尾の「出典」にリンクを載せる。確認できない数値は「約」「概算」などと明記する。
- 公開ページに載せないもの：学生の名前、トラブルや個別事情に関わる企業名、個人的なエピソード、不正行為の具体的な手口（注意喚起の形に言い換える）、Zoomのリンク。

### デザイン
- 直前のDayのページの `<style>` を引き継ぐ（M PLUS Rounded 1c、ドット背景、3pxの縁取りと影、`:root` の色変数、`prefers-color-scheme: dark` 対応）。
- 構成：一覧へ戻るリンク → hero（chip に `Day{N}`、h1 に本題、p に副題、絵文字）→ intro（この回の内容）→ セクション（`.sec` のアイコン付き見出し）→ 出典。
- グラフの色：ライト `#2a78d6 / #eb6834 / #1baf7a`、ダーク `#3987e5 / #d95926 / #199e70`。
- 表はスマホで `.tbl.cards`（`data-label` をJSで付与）のカード表示にする。SVGは `max-width` を指定してラベルの重なりを防ぐ。

### 表示確認
- `python3 scripts/build_site.py` でビルドし、Playwright で PC（1100〜1366px）とスマホ（390px）、ライト／ダークを確認する。
- スマホで `document.documentElement.scrollWidth` が 390 であること（横にはみ出さない）。
- 画像などルート絶対パスの確認は `file://` では読めないので、`python3 -m http.server -d dist 8765` で開く。
- Chromium は `/opt/pw-browsers/chromium-*/chrome-linux*/chrome` を glob で探して `executable_path` に渡す。Python の playwright / pillow が無ければ `python3 -m pip install -q playwright pillow`。

## 講義メモ（講義のまとめ）と文字起こし

### 文字起こしの取得と保存
1. Plaud から取得：`list_files`（`date_from`/`date_to` に講義日）で録音を探し、`get_transcript`（`limit` 500）で取得する。結果はファイルに保存されるので、JSON の `segments` をテキストに変換する。
2. 保存先は **非公開リポジトリ `katsuagezzz/inopro`**（このリポジトリには置かない）：
   - `transcripts/jizen/YYYY-MM-DD_day{N}_transcript.txt`（形式：`HH:MM:SS 話者` の行の次に発言、空行区切り。学生は `Speaker N` のまま）
   - `transcripts/README.md` の表に1行追加（ファイル名／回と日付／前半・後半の内容の要約／「Plaud から取得」）
   - PR のベースブランチは `claude/gallant-euler-7h6wob`。マージはユーザーの指示があってから。

### まとめページの構成
1. 資料へのリンクボタン（`📖 Day{N}の資料「…」を開く`）
2. 🎯 要点（5〜6項目の番号付きリスト）
3. 講義の流れに沿ったセクション（志村パート → AI講座（秋山先生）パート）。表・フロー・比較の箱で図にする
4. ❓ 授業で答えられなかった質問：問い／その場の状況（`ctx`）／答え（または答えの例）。学生が答えられなかった問い、説明が省略された用語を拾う
5. 考えてみよう（任意。提出物にはしない）

- 学生の名前は載せない。講師（志村・秋山先生）の名前は可。
- 聞き取りの誤り（例：「40秒」→ Zoom無料版は40分）は事実を確認して直す。

## Classroom 投稿文の形式

チャットに貼れるプレーンテキストで出す（Markdownの見出し・太字は使わない）。

```
【実習Ⅰ Ⅱ 2D】Day{N} 資料「{本題}」

{1〜2行の案内（授業前に目を通す、など）}

■ 授業のZoomリンク        ← オンライン授業のときだけ。リンクはユーザーから受け取ったものを使う
https://...

■ 資料
https://jizen.pages.dev/materials/jizen_day{N}

■ テーマ
・…

■ 事前準備
・…

■ ワーク1：…
…

■ 注意
・…
```

- まとめの投稿は件名を `【実習Ⅰ Ⅱ 2D】Day{N}（M/D）講義のまとめ` とし、まとめのURL、内容の箇条書き、当日の資料のURLを載せる。
- 提出物がない回は「提出物」の項目を入れない。日時・期限など分からない情報は書かずに、追記が必要な点をユーザーに伝える。
- Zoomのリンクは投稿文にだけ書き、サイトやリポジトリには載せない。
