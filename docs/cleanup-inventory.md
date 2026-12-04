# 整理候補の一覧(2026-12-04、削除は未実施・オーナー承認待ち)
調査: git管理下317ファイルを確認。ステージング用コピー(staging/tmp/bak等)は見つからず。

| 候補 | 理由 | 提案 |
|---|---|---|
| `pine/*.pine` | 旧1時間足版。日足の本体と別物(CLAUDE.md記載) | archive/ へ移動 |
| `docs/ci-test-failure-2026-11.md` | 過去の障害メモ(完了済みの可能性) | archive/ へ移動 |
| `docs/boat-data-license-inquiry.md` と `docs/commercial-options.md` | 内容が一部重複の可能性 | 統合は要確認(保留) |
| `keiba/site/data.json` 等と GitHub raw 読み | 同梱ファイルは取得失敗時の予備 | 残す |
| `boat/site/pre*.json` `live*.json` | 定期更新で上書きされる生成物 | 残す |

削除・移動はまだ行っていません。承認をください。
