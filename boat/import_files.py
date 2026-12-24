"""自分のブラウザで公式サイトからダウンロードしたファイル(番組表B・競走成績K)を取り込む。

公式がプログラムからのアクセスを拒否している間の、手動のつなぎ。ここから公式サイトには一切アクセスしない。
- b261224.lzh / k261223.lzh、または解凍した B261224.TXT などを受け取る(名前が変わっていても中身で種類を判定)
- 対象の場(boat/venues.py)のブロックを取り出して保存し、今日以降の番組表があれば live*.json(レースの箱だけ)を作る
使い方: python -m boat.import_files ファイル...   (ふだんは scripts/boat_import.sh から)
"""
from __future__ import annotations

import io
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import lhafile

from boat import scrape, venues

JST = timezone(timedelta(hours=9))
MAX_BYTES = 5_000_000  # 公式のファイルは数百KB。大きすぎるものは別物


class ImportFailed(ValueError):
    pass


def _dates(name: str) -> set[date]:
    out = set()
    for m in re.finditer(r"(?<!\d)(?:20)?(\d{2})(\d{2})(\d{2})(?!\d)", name):
        try:
            out.add(date(2000 + int(m[1]), int(m[2]), int(m[3])))
        except ValueError:
            pass
    return out


def read_file(path: Path) -> tuple[str, date, str]:
    """→ (種類 'B'|'K', 日付, 全場ぶんのテキスト)。"""
    raw, names = path.read_bytes(), [path.name]
    if len(raw) > MAX_BYTES:
        raise ImportFailed(f"{path.name}: 大きすぎます(公式の番組表・競走成績ではなさそうです)")
    if raw[2:5] == b"-lh":
        z = lhafile.Lhafile(io.BytesIO(raw))
        info = z.infolist()[0]
        if info.file_size > MAX_BYTES:
            raise ImportFailed(f"{path.name}: 中身が大きすぎます")
        names.insert(0, info.filename)
        raw = z.read(info.filename)
    text = raw.decode("cp932", "ignore")
    kinds = set(re.findall(r"\d{2}([BK])BGN", text))
    if len(kinds) != 1:
        raise ImportFailed(f"{path.name}: 番組表(B)でも競走成績(K)でもありません")
    # 日付は中身から。ブロックの見出しに書いてある日付で、いちばん多いもの
    found = re.findall(r"(20\d{2})[年/]\s*(\d{1,2})[月/]\s*(\d{1,2})", unicodedata.normalize("NFKC", text))
    inside = [date(int(y), int(m), int(d)) for y, m, d in found]
    named = next((x for x in map(_dates, names) if x), set())
    day = max(set(inside), key=inside.count) if inside else next(iter(named), None)
    if day is None:
        raise ImportFailed(f"{path.name}: 日付が分かりません(ファイル名を変えずに渡してください)")
    if inside and named and day not in named:
        raise ImportFailed(f"{path.name}: ファイル名の日付と中身の日付({day})が違います")
    return kinds.pop(), day, text


def save(kind: str, day: date, text: str, today: date) -> dict[str, int]:
    """場ごとに保存。{場コード: 文字数}。結果が途中までのもの(見出しだけ)は保存しない。"""
    out = {}
    for v in venues.VENUES:
        block = scrape.venue_block(text, kind, v)
        out[v] = len(block)
        if 0 < len(block) < scrape.MIN_BLOCK:
            out[v] = -1
            continue
        if not block and (today - day).days <= 3:
            continue  # 直近の「空」は、まだ載っていないだけかもしれない
        f = venues.cache_dir(v) / f"{kind}{day:%Y%m%d}.txt"
        if not block and f.exists() and f.stat().st_size >= scrape.MIN_BLOCK:
            continue  # あるデータを空で上書きしない
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(block, encoding="utf-8")
    return out


def write_live(now: datetime) -> dict[str, list[str]]:
    """今日以降の番組表がある場だけ、レースの箱を作る(展示・オッズは空)。{場コード: [日付]}"""
    out = {}
    for v in venues.VENUES:
        days = []
        for f in sorted(venues.cache_dir(v).glob("B*.txt")):
            d = date(int(f.stem[1:5]), int(f.stem[5:7]), int(f.stem[7:9]))
            if d >= now.date() and f.stat().st_size >= scrape.MIN_BLOCK:
                days.append({"date": str(d), "races": [{"race_no": n} for n in range(1, 13)]})
        live = {"asof": now.strftime("%Y-%m-%d %H:%M"), "manual": True, "days": days}
        venues.site_file("live", v).write_text(json.dumps(live, ensure_ascii=False), encoding="utf-8")
        out[v] = [x["date"] for x in days]
    return out


def main(paths: list[str], now: datetime | None = None) -> None:
    now = now or datetime.now(JST)
    items = [read_file(Path(p)) for p in paths]  # 1つでも読めなければ、何も保存せずに止まる
    for kind, day, text in items:
        got = save(kind, day, text, now.date())
        what = "番組表" if kind == "B" else "結果"
        print(f"{day} {what}:", " / ".join(
            f"{venues.VENUES[v]} {'あり' if n > 0 else '途中(まだ使えません)' if n < 0 else '開催なし'}" for v, n in got.items()))
    for v, days in write_live(now).items():
        print(f"[{venues.VENUES[v]}] 予想するレース:", "・".join(days) or "なし")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("使い方: python -m boat.import_files b261224.lzh k261223.lzh ...")
    try:
        main(sys.argv[1:])
    except ImportFailed as e:
        sys.exit(f"取り込めませんでした: {e}")
