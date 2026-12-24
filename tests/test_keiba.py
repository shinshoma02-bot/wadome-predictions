import numpy as np
import pandas as pd

from keiba.model import race_normalize
from keiba.upcoming import parse_entries

HTML = """
<table class="basic narrow-xy striped"><caption>
<div class="date_line"><div class="cell date">2026年11月1日（日曜） 4回東京11日</div><div class="cell time">発走時刻：<strong>15時40分</strong></div></div>
<div class="race_number"><img alt="11レース"></div>
<div class="race_title"><h2><span class="race_name">天皇賞(秋)<img alt="GⅠ"></span></h2>
<div class="type"><div class="cell category">3歳以上</div><div class="cell class">オープン</div>
<div class="cell course">コース：2,000<span class="unit">メートル</span><span class="detail">（芝・左）</span></div></div></div>
</caption><tbody>
<tr><td class="waku">1</td><td class="num">1</td><td class="horse"><a>アー</a></td><td class="h_weight">438 kg (+8)</td>
<td class="age">牡4</td><td class="weight">58.0 kg</td><td class="jockey"><a>C.ルメール</a></td><td class="trainer"><a>和田 勇介</a></td><td class="odds">2.1</td></tr>
<tr><td class="waku">2</td><td class="num">2</td><td class="horse"><a>ベー</a></td><td class="h_weight">470 kg (-2)</td>
<td class="age">牝5</td><td class="weight">56.0 kg</td><td class="jockey">▲ 木幡 巧也</td><td class="trainer"><a>牧 光二</a></td><td class="odds">5.5</td></tr>
</tbody></table>
"""


def test_parse_entries_reads_race_and_odds_rank():
    rows = parse_entries(HTML)
    assert len(rows) == 2
    a, b = rows
    assert (a["venue"], a["race_no"], a["grade"], a["ground"], a["dist"]) == ("東京", 11, "G1", "芝", 2000)
    assert (a["horse"], a["sex"], a["age"], a["bw"], a["bw_diff"], a["weight"]) == ("アー", "牡", 4, 438.0, 8.0, 58.0)
    assert a["jockey"] == "C.ルメール" and b["jockey"] == "木幡巧也"  # 見習い印と空白は除く(過去データの表記に合わせる)
    assert (a["pop"], b["pop"]) == (1, 2)


def test_parse_entries_without_odds_has_no_popularity():
    rows = parse_entries(HTML.replace(">2.1<", ">---<").replace(">5.5<", ">---<"))
    assert [r["pop"] for r in rows] == [0, 0]


def test_race_normalize_sums_to_total_per_race():
    p = np.array([0.2, 0.3, 0.5, 0.1, 0.1])
    ids = pd.Series(["a", "a", "a", "b", "b"])
    out = race_normalize(p, ids, 1.0)
    assert abs(out[:3].sum() - 1) < 1e-9 and abs(out[3:].sum() - 1) < 1e-9


def test_blocked_stops_at_once(monkeypatch):
    """403 は「出馬表がまだ無い」と取り違えず、1回で止まる。"""
    import pytest

    from keiba import scrape, scrape_all, upcoming

    calls = []

    class R:
        status_code = 403
        content = b""

    for m, run in ((upcoming, upcoming.fetch), (scrape_all, lambda: scrape_all.post("/x", "y"))):
        calls.clear()
        monkeypatch.setattr(m.requests, "post", lambda *a, **k: (calls.append(1), R())[1])
        with pytest.raises(scrape.Blocked):
            run()
        assert len(calls) == 1


def test_top3_probs_sum_to_one():
    from keiba.model import top3_probs

    p = np.array([0.4, 0.25, 0.15, 0.1, 0.07, 0.03])
    t = top3_probs(p, 0.85, 0.7)
    assert abs(t.sum() - 1) < 1e-9
    assert np.allclose(t.sum(axis=(1, 2)), p)  # 1着の確率は元のまま
    assert t[0, 0, 1] == t[0, 1, 1] == t[1, 0, 1] == 0


def test_clean_jockey_removes_apprentice_marks():
    from keiba.model import clean_jockey

    assert list(clean_jockey(pd.Series(["▲和田陽希", "C.ルメール", "◇藤田菜七子"]))) == ["和田陽希", "C.ルメール", "藤田菜七子"]


def test_recent_joins_prediction_and_result(tmp_path, monkeypatch):
    from keiba import forward

    monkeypatch.setattr(forward, "RECENT", tmp_path / "recent.json")
    base = dict(venue="中山", no=1, name="x", klass="未勝利", grade="", start="10時00分", snap="s", with_odds=True)
    store = {"a": dict(base, date="2026-12-05", horses=[[1, "アー", 0.6, 1.5], [2, "ベー", 0.4, 3.0]]),
             "b": dict(base, date="2026-12-26", horses=[[1, "シー", 1.0, 1.1]])}  # 結果がまだ
    res = {("2026-12-05", "中山", 1, 1): (2, 0, 110, 1, "騎手A", "芝", 2000, "良"),
           ("2026-12-05", "中山", 1, 2): (1, 300, 150, 2, "騎手B", "芝", 2000, "良")}
    assert forward.write_recent(store, res) == 1
    import json
    r = json.loads((tmp_path / "recent.json").read_text())["races"][0]
    assert (r["dist"], r["n"], r["horses"][1]["place"], r["horses"][1]["wp"]) == (2000, 2, 1, 300)


def test_keiba_routes_and_robots():
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app

    paths = {r.path for r in create_app(Settings(webhook_secret="x")).routes if hasattr(r, "path")}
    assert {"/keiba/recent.json", "/keiba/races.json", "/keiba/data.json"} <= paths
    assert "Disallow: /keiba/" in TestClient(create_app(Settings(webhook_secret="x"))).get("/robots.txt").text
