#!/usr/bin/env python3
"""public/ を dist/ にコピーし、HTML 一覧ページ (index.html) を自動生成する。"""
import html
import re
import shutil
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "public"
DIST = ROOT / "dist"
SITE_TITLE = "実習Ⅰ Ⅱ 2D"
SITE_LEAD = "インターンに行く前に読んでおく資料"
JST = timezone(timedelta(hours=9))
# カードの色と絵文字を順番に割り当てる
COLORS = ["pink", "orange", "blue", "green", "purple", "yellow"]
EMOJIS = ["📝", "🤝", "💼", "📣", "🌱", "⭐"]


def page_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    return html.unescape(m.group(1).strip()) if m and m.group(1).strip() else path.stem


def split_title(title: str) -> tuple[str, str, str]:
    """「Day3 本題 - 副題」を (Day3, 本題, 副題) に分ける。"""
    m = re.match(r"(Day\s*\d+)\s*(.*)", title)
    day, rest = (m.group(1), m.group(2)) if m else ("", title)
    main, _, sub = rest.partition(" - ")
    return day, main.strip(), sub.strip()


def is_summary(path: Path) -> bool:
    return "_summary" in path.name


def day_number(path: Path) -> int:
    """タイトルの「DayN」の N。ファイル名と Day がずれている旧ページにも対応する。"""
    m = re.match(r"Day\s*(\d+)", page_title(path))
    return int(m.group(1)) if m else -1


def card(i: int, path: Path, color: str) -> str:
    href = "/" + html.escape(path.relative_to(DIST).as_posix())
    day, main, sub = split_title(page_title(path))
    badge = f'<span class="day">{html.escape(day)}</span>' if day else ""
    subline = f'<span class="sub"><span>{html.escape(sub)}</span></span>' if sub else ""
    return (
        f'    <li><a class="card c-{color}{" is-summary" if is_summary(path) else ""}" href="{href}" title="{html.escape(page_title(path))}">'
        f'{badge}<span class="emoji">{EMOJIS[i % len(EMOJIS)]}</span>'
        f'<span class="ttl">{html.escape(main)}</span>{subline}'
        f'<span class="go">読む →</span></a></li>'
    )


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC, DIST)

    pages = sorted(
        (p for p in DIST.rglob("*.html") if p.name != "index.html" or p.parent != DIST),
        # 数字は数値として比べる（day10 が day2 より後に並ぶように）
        key=lambda p: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", str(p.relative_to(DIST)))],
    )
    # 色と絵文字は古い順の位置で決める（新しい資料が増えても既存カードの色が変わらない）
    color_index = {p: i for i, p in enumerate(pages)}
    # 表示は新しい順：タイトルの Day 番号が大きいものを先に、同じ Day ではまとめ（講義後に作る）を先に
    # 色は Day ごとに決める（同じ Day の資料・まとめ・補足資料は同じ色。まとめは CSS で薄くする）
    days = sorted({day_number(p) for p in pages})
    day_color = {d: COLORS[i % len(COLORS)] for i, d in enumerate(days)}
    pages.sort(key=lambda p: (day_number(p), is_summary(p), color_index[p]), reverse=True)
    items = "\n".join(card(color_index[p], p, day_color[day_number(p)]) for p in pages) or (
        '    <li class="empty">まだ資料はありません。</li>'
    )

    updated = datetime.now(JST).strftime("%Y-%m-%d %H:%M")
    (DIST / "index.html").write_text(
        f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{SITE_TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;700;800&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg:#fff8ee; --dots:#ffd9b8; --card:#ffffff; --ink:#22202b; --muted:#6c6878; --edge:#22202b;
    --pink:#ff5c8a; --pink-bg:#ffe3ec; --orange:#ff8a3d; --orange-bg:#ffe9d9;
    --yellow:#e0a800; --yellow-bg:#fff4cc; --green:#2bb673; --green-bg:#dcf7e8;
    --blue:#3d8bff; --blue-bg:#e0edff; --purple:#9b5cff; --purple-bg:#efe4ff;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg:#1b1824; --dots:#2c2738; --card:#262233; --ink:#f4f1fa; --muted:#b2acc2; --edge:#0c0a12;
      --pink-bg:#40202d; --orange-bg:#40291b; --yellow-bg:#3d3418; --green-bg:#173528;
      --blue-bg:#1a2a45; --purple-bg:#2e2147;
    }}
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; color:var(--ink); line-height:1.7;
    font-family:"M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Hiragino Sans","Noto Sans JP",sans-serif;
    background-color:var(--bg);
    background-image:radial-gradient(var(--dots) 1.5px, transparent 1.5px); background-size:22px 22px; }}
  main {{ max-width:1180px; margin:0 auto; padding:24px 16px 64px; }}
  .hero {{ position:relative; overflow:hidden; display:flex; flex-wrap:wrap; align-items:center; column-gap:14px; row-gap:2px;
    padding:10px 64px 10px 20px; border:3px solid var(--edge); border-radius:20px;
    background:linear-gradient(135deg,#ff5c8a 0%,#ff8a3d 45%,#ffc531 100%); color:#fff; box-shadow:5px 5px 0 var(--edge); }}
  .hero::after {{ content:""; position:absolute; right:-40px; top:-50px; width:130px; height:130px; border-radius:50%;
    background:rgba(255,255,255,.18); }}
  .hero .chip {{ display:inline-block; background:#fff; color:#22202b; font-weight:800; font-size:.75rem;
    border:2px solid #22202b; border-radius:999px; padding:1px 10px; transform:rotate(-2deg); }}
  .hero h1 {{ margin:0; font-size:clamp(1.3rem,4vw,1.6rem); font-weight:800; line-height:1.25;
    text-shadow:2px 2px 0 rgba(34,32,43,.35); }}
  .hero p {{ margin:0; font-weight:700; font-size:.9rem; }}
  .hero .deco {{ position:absolute; right:18px; top:50%; transform:translateY(-50%) rotate(10deg); font-size:1.9rem; }}
  @media (max-width:600px) {{ .hero {{ padding:8px 52px 9px 14px; }} .hero p {{ flex-basis:100%; font-size:.8rem; }} .hero .deco {{ right:12px; font-size:1.6rem; }} }}
  .updated {{ display:inline-block; margin:10px 0 12px; font-size:.8rem; font-weight:700; color:var(--muted);
    background:var(--card); border:2px solid var(--edge); border-radius:999px; padding:2px 12px; }}
  ul {{ list-style:none; padding:0; margin:0; display:grid; gap:16px;
    grid-template-columns:repeat(auto-fill, minmax(170px, 1fr)); }}
  li {{ min-width:0; }}
  .card {{ position:relative; display:flex; flex-direction:column; aspect-ratio:1 / 1; overflow:hidden;
    text-decoration:none; color:var(--ink); background:var(--card);
    border:3px solid var(--edge); border-radius:20px; padding:17px 14px 9px; box-shadow:4px 4px 0 var(--edge);
    transition:transform .12s, box-shadow .12s; }}
  .card:hover, .card:focus-visible {{ transform:translate(-2px,-2px); box-shadow:6px 6px 0 var(--edge); outline:none; }}
  .card:active {{ transform:translate(3px,3px); box-shadow:1px 1px 0 var(--edge); }}
  .card::before {{ content:""; position:absolute; inset:0 0 auto 0; height:10px; background:var(--cs, var(--c));
    border-bottom:3px solid var(--edge); }}
  .day {{ align-self:flex-start; display:inline-block; background:var(--cs, var(--c)); color:#fff; font-weight:800; font-size:.9rem;
    letter-spacing:.04em; border:2px solid var(--edge); border-radius:9px; padding:0 10px; transform:rotate(-4deg); margin-top:2px; }}
  .emoji {{ position:absolute; right:10px; top:16px; font-size:1.7rem; transform:rotate(8deg); }}
  .ttl {{ flex:none; display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:2; overflow:hidden;
    font-size:1rem; font-weight:800; line-height:1.32; margin-top:8px; }}
  .sub > span {{ display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:2; overflow:hidden; }}
  .sub {{ flex:none; display:block;
    margin-top:5px; font-size:.74rem; font-weight:700; line-height:1.4; color:var(--ink);
    background:var(--cb); border-radius:10px; padding:3px 8px; }}
  .go {{ margin-top:auto; text-align:right; font-weight:800; font-size:.8rem; line-height:1.3; color:var(--c); padding-top:2px; }}
  @media (max-width:600px) {{
    ul {{ grid-template-columns:repeat(2, minmax(0,1fr)); gap:12px; }}
    .card {{ padding:18px 10px 10px; border-radius:16px; }}
    .day {{ font-size:.82rem; padding:0 8px; }}
    .emoji {{ font-size:1.4rem; right:8px; top:14px; }}
    .ttl {{ font-size:.92rem; margin-top:8px; }}
    .sub {{ font-size:.7rem; }}
    .go {{ font-size:.76rem; }}
  }}
  .c-pink {{ --c:var(--pink); --cb:var(--pink-bg); }} .c-orange {{ --c:var(--orange); --cb:var(--orange-bg); }}
  .c-yellow {{ --c:var(--yellow); --cb:var(--yellow-bg); }} .c-green {{ --c:var(--green); --cb:var(--green-bg); }}
  .c-blue {{ --c:var(--blue); --cb:var(--blue-bg); }} .c-purple {{ --c:var(--purple); --cb:var(--purple-bg); }}
  /* 講義のまとめ：同じ Day の色を薄くする（ライトは白、ダークはカード色に寄せる） */
  .card.is-summary {{ --cs:color-mix(in srgb, var(--c) 50%, var(--card)); }}
  .card.is-summary .day {{ color:var(--ink); }}
  .empty {{ background:var(--card); border:3px dashed var(--muted); border-radius:22px; padding:20px; text-align:center; }}
</style>
</head>
<body>
<main>
  <header class="hero">
    <span class="chip">インターン実習</span>
    <h1>{SITE_TITLE}</h1>
    <p>{SITE_LEAD}</p>
    <span class="deco">🎒</span>
  </header>
  <span class="updated">最終更新 {updated}（JST）</span>
  <ul>
{items}
  </ul>
</main>
</body>
</html>
""",
        encoding="utf-8",
    )
    # 404.html が無いと Cloudflare Pages は存在しない URL にもトップページを返し、
    # 相対リンクが /materials/materials/... のように崩れるため、必ず用意する。
    (DIST / "404.html").write_text(
        f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>ページが見つかりません｜{SITE_TITLE}</title>
<style>
  body {{ margin:0; min-height:100vh; display:grid; place-items:center; background:#fff8ee; color:#22202b;
    font-family:"Hiragino Maru Gothic ProN","Hiragino Sans","Noto Sans JP",sans-serif; text-align:center; padding:16px; }}
  @media (prefers-color-scheme: dark) {{ body {{ background:#1b1824; color:#f4f1fa; }} }}
  h1 {{ font-size:1.4rem; }}
  a {{ display:inline-block; margin-top:12px; font-weight:800; color:inherit; border:3px solid currentColor;
    border-radius:999px; padding:6px 18px; text-decoration:none; }}
</style>
</head>
<body>
<main>
  <h1>ページが見つかりません</h1>
  <p>URLが変わったか、まちがっている可能性があります。</p>
  <a href="/">← {SITE_TITLE} の一覧へ</a>
</main>
</body>
</html>
""",
        encoding="utf-8",
    )
    print(f"Built {len(pages)} page(s) into {DIST}")


if __name__ == "__main__":
    main()
