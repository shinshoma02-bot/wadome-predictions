# ファイル整理: 重複・ステージング用コピー・古い文書の洗い出し(2026-12-03)

**まだ何も削除・移動していません。** 削除はオーナーの承認後。

## A. 同じ内容の二重管理(意図的な「同梱の予備」の可能性が高い。残すのが妥当)
| 対象 | 重複先 | 理由 |
|---|---|---|
| `keiba/site/{data,forward,upcoming}.json` | `keiba/data/forward.json` ほか | Flyのイメージ同梱の予備。GitHub raw が取れないとき用(`app/site_data.py`) |
| `boat/site/*.json`(data/live/next/pre/summary) | `boat/data/` の元データ | 同上 |
| `pachinko/site/data.json` | `pachinko/` 生成物 | 画面用 |
→ 削除すると取得失敗時の表示が壊れる。**削除しない案を推奨**。

## B. 古い・用途が終わった可能性(要確認。移動は archive へ)
| ファイル | 状況 | 提案 |
|---|---|---|
| `docs/ci-test-failure-2026-11.md` | うみの調査メモ。`tests/test_boat.py::test_live_probs_match_model_formula` はまだ `pre_14.json` の `races[0]` 固定で、**未修正に見える**(会場14が空の日に落ちる) | 修正後に `docs/archive/` へ |
| `pine/*.pine` | 旧1時間足版(CLAUDE.mdで「本体とは別物」) | 要確認。`docs/archive/` 相当へ移すか据え置き |
| `research/*.py` | 検証済みスクリプト(結果は `docs/research-2026-10.md`) | 再現用に残すのが妥当 |
| `docs/pachinko-sources-2026-11.md` | パチンコ関連の調査メモ | 開発継続なら残す。止めたなら archive |

## C. ステージング用コピー
- 該当なし(`*staging*`/`*copy*`/`*.bak` 等のファイルは追跡対象に無い。内容が同一のファイルも `__init__.py`(空)以外に無し)。
- 注意: `boat/data/raw/**` に同名の月別 `.json.gz` が場ごとに並ぶ(場が別なので重複ではない)。

## D. 次の手順
1. オーナーが B の移動/削除方針を決める
2. 運用部が `docs/archive/`・`memos/archive/` へ移す(`git mv`)
