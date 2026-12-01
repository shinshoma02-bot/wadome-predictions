# ファイル整理: 洗い出し一覧(2026-12-01、**削除はしていない。承認待ち**)

## 重複・ステージング用コピー
- 内容が同一のファイル: 空の `__init__.py` 7個だけ(必要なので削除不可)
- 名前に copy/staging/old/bak/tmp を含む追跡ファイル: なし
- 依頼・連絡箱ファイルの重複: UMI_REQUESTS.md 以外に無し(今回 memos/ を新設、これを正とした)

## 圧縮/アーカイブの候補(移動のみ、承認後)
- `docs/ci-test-failure-2026-11.md`: 過去のCI不具合メモ。解決済みなら `docs/archive/` へ
- `docs/pachinko-sources-2026-11.md`: 調査メモ(pachinko は一旦保留?)→ 現役でなければ archive
- `pine/*.pine`: 旧1時間足版(CLAUDE.md に「本体とは別物」と記載)→ archive 候補
- `research/*.py` 30本: 結果は `docs/research-2026-10.md` に集約済み。再現用に残すなら現状維持(容量は小さい)
- 競馬/ボートの定期更新コミット(`keiba: 定期更新 …`)は履歴が増えるだけで整理対象外

## 決めたこと
- 正の連絡箱: `memos/MEMO_<部コード>.md`、うみ依頼: `UMI_REQUESTS.md`
- アーカイブ先: `docs/archive/`(完了済み依頼・古い引き継ぎ・解決済みメモ)
