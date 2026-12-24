"""ボートレース公式の過去データ(番組表B・競走成績K)から対象の場(boat/venues.py: 丸亀・鳴門・児島)だけ抜き出して保存する。

- 取得元: https://www1.mbrace.or.jp/od2/{B,K}/YYYYMM/{b,k}YYMMDD.lzh (robots.txt は全許可)
  それでも1秒あけて、同じ日は二度取らない(取得済みはキャッシュ)
- 1日分のファイルは全24場ぶんが入っているので、対象の場のブロックだけ boat/_cache/(丸亀)・boat/_cache/<場コード>/ に保存(git管理外)。1回のダウンロードで全場ぶん取る
- 開催のない日は空ファイルを置く(次回から取りに行かない)
使い方: python -m boat.scrape 2023-01-01 2026-11-04
"""
from __future__ import annotations

import io
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import lhafile
import requests

from boat import venues

BASE = "https://www1.mbrace.or.jp/od2"
HERE = Path(__file__).parent
CACHE = HERE / "_cache"
UA = "tradeExperience-boat-research/0.1 (personal study; 1 req/sec)"
DELAY = 1.0

LOOKBACK = 180  # 抜けを探しに戻る日数の上限
MIN_BLOCK = 200  # これより短いブロックは見出しだけ(レースの途中で取った等)=未完成とみなす

_last = 0.0
_lock = threading.Lock()
_blocked = False


class FetchError(RuntimeError):
    """取得に失敗した(「開催なし」とは別物。空データとして保存してはいけない)。"""


class Blocked(FetchError):
    """公式サイトがアクセスを拒否している(403)。回避や連打はせず、ただちに止める。"""


def _check_blocked(r=None, url: str = "") -> None:
    global _blocked
    if r is not None and r.status_code == 403:
        _blocked = True
    if _blocked:
        raise Blocked(f"公式サイトがアクセスを拒否しています(403) {url}".strip())


def fetch_lzh(kind: str, d: date) -> bytes | None:
    """kind='B'|'K'。404(まだ無い・開催なし)なら None。拒否は Blocked、その他の失敗は FetchError。"""
    global _last
    ym = d.strftime("%Y%m")
    url = f"{BASE}/{kind}/{ym}/{kind.lower()}{d.strftime('%y%m%d')}.lzh"
    for i in range(3):
        # 全スレッド合計で1秒に1リクエストまで(応答が遅いので並列で待ち時間を埋める)
        with _lock:
            _check_blocked(url=url)
            wait = DELAY - (time.time() - _last)
            if wait > 0:
                time.sleep(wait)
            _last = time.time()
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
            _check_blocked(r, url)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            time.sleep(3 * (i + 1))
    raise FetchError(f"取得できませんでした: {url}")


def get_html(url: str) -> str:
    """公式サイトのページを取る(全スレッド合計で1秒に1リクエスト)。失敗したら空文字(403 の拒否だけは Blocked)。"""
    global _last
    for i in range(3):
        with _lock:
            _check_blocked(url=url)
            wait = DELAY - (time.time() - _last)
            if wait > 0:
                time.sleep(wait)
            _last = time.time()
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
            _check_blocked(r, url)
            if r.status_code == 200:
                return r.text
            if r.status_code == 404:
                return ""
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    return ""


def venue_block(text: str, kind: str, venue: str = venues.DEFAULT) -> str:
    """全場ぶんのテキストから、その場のブロック(15BBGN〜15BEND など)を取り出す。"""
    beg, end = f"{venue}{kind}BGN", f"{venue}{kind}END"
    i = text.find(beg)
    if i < 0:
        return ""
    j = text.find(end, i)
    return text[i : (j + len(end) if j >= 0 else len(text))]


def extract(raw: bytes, kind: str, vs=None) -> dict[str, str]:
    """{場コード: ブロック}(その日その場の開催が無ければ空文字)。"""
    vs = list(vs or venues.VENUES)
    z = lhafile.Lhafile(io.BytesIO(raw))
    for info in z.infolist():
        text = z.read(info.filename).decode("cp932", "ignore")
        return {v: venue_block(text, kind, v) for v in vs}
    return {v: "" for v in vs}


def get_day(kind: str, d: date, today: date, vs=None) -> dict[str, str]:
    """1日ぶんを取る(全場まとめて1回のダウンロード)。{場コード: ブロック} を返す。"""
    vs = list(vs or venues.VENUES)
    recent = (today - d).days <= 3
    # 結果(K)は開催日の途中や当日に取ると未完成のことがある。直近の日は毎回取り直す
    recent_k = kind == "K" and (today - d).days <= 2
    out: dict[str, str] = {}
    need = []
    for v in vs:
        f = venues.cache_dir(v) / f"{kind}{d:%Y%m%d}.txt"
        # 直近で中身が空のキャッシュは、前の取得が早すぎたものなので取り直す
        stale_empty = recent and f.exists() and f.stat().st_size == 0
        partial = f.exists() and 0 < f.stat().st_size < MIN_BLOCK  # 見出しだけ=途中で取ったもの
        if f.exists() and not recent_k and not stale_empty and not partial:
            out[v] = f.read_text(encoding="utf-8")
        else:
            need.append(v)
    if not need:
        return out
    raw = fetch_lzh(kind, d)
    blocks = extract(raw, kind, need) if raw is not None else {v: "" for v in need}
    for v in need:
        block = blocks.get(v, "")
        out[v] = block
        # 直近は「まだ公開されていない」「その場のブロックがまだ入っていない」だけかもしれないので、空はキャッシュしない
        if not block and recent:
            continue
        if raw is None and recent:
            continue
        f = venues.cache_dir(v) / f"{kind}{d:%Y%m%d}.txt"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(block, encoding="utf-8")
    return out


def resume_from(today: date) -> date:
    """どこから取り直すか。ふだんは7日前。結果(K)が抜けている日・未完成の日がもっと前にあれば、そこまで戻る。
    (手動で新しい日だけ取り込んだあとでも、間の空白を見落とさない)"""
    start = today - timedelta(days=7)
    limit = today - timedelta(days=LOOKBACK)  # 何年も前の小さな抜けのために、大量に取り直さない
    for v in venues.VENUES:
        files = {f.stem[1:]: f.stat().st_size for f in venues.cache_dir(v).glob("K*.txt")}
        if not files:
            continue
        first = min(files)
        d = max(limit, date(int(first[:4]), int(first[4:6]), int(first[6:])))
        while d < start:
            size = files.get(f"{d:%Y%m%d}")
            if size is None or 0 < size < MIN_BLOCK:
                start = d
                break
            d += timedelta(days=1)
    return start


def main(a: date, b: date) -> None:
    today = date.today()
    days = [b - timedelta(days=i) for i in range((b - a).days + 1)]  # 新しい日から
    jobs = [(k, d) for d in days for k in ("B", "K")]
    done = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for _ in ex.map(lambda j: get_day(j[0], j[1], today), jobs):
            done += 1
            if done % 100 == 0:
                print(done, "/", len(jobs), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["resume-from"]:
        print(resume_from(date.today()))
        sys.exit()
    s = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date(2023, 1, 1)
    e = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today()
    try:
        main(s, e)
    except FetchError as err:
        sys.exit(f"取得失敗: {err}")
