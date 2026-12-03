# 整理候補一覧（2026-12-03・削除はオーナー承認後。まだ何も消していない）
重複・ステージング用コピーは名前検索で見つからず（*copy*/*staging*/*.bak なし）。以下は「古い/重複の疑い」。
| 候補 | 理由 | 提案 |
|---|---|---|
| pine/*.pine | 旧1時間足版。日足の本体とは別物（CLAUDE.md記載） | 残す or archive へ |
| docs/ci-test-failure-2026-11.md | 過去のCI失敗メモ（解決済みなら） | docs/archive/ へ移動 |
| docs/boat-data-license-inquiry.md と commercial-options.md | 内容が一部重なる可能性 | 統合を検討（要確認） |
| boat/site/pre*.json, live*.json, next*.json | 自動生成物（毎回コミットされ履歴が肥大） | 生成物として扱いを検討 |
| keiba/data/all/*.csv.gz | 21MB。コンテナ使い捨てのためコミット必須 | 残す |
