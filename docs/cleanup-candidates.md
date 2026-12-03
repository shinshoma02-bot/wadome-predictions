# 整理の候補一覧(2026-12-03、**削除はオーナー承認後。まだ何も消していない**)
## 重複ファイル(内容ハッシュ一致、追跡対象)
- 空の `__init__.py` 7件(app, app/brokers, app/forward, app/runner, boat, keiba, pachinko): パッケージに必要 → **残す**
- それ以外の内容重複: なし
## 古い/退避/ステージング用コピー
- 名前に old/tmp/backup/copy/staging を含む追跡ファイル: なし
- `pine/`(旧1時間足版、日足本体とは別物。CLAUDE.md記載): 削除候補(要承認)。現在は未使用
- `docs/ci-test-failure-2026-11.md`: 解決済みなら `memos/archive/` へ移す候補(要確認)
## 要判断
- `keiba/data/`・`boat/data/` はコンテナ使い捨てのため意図的にコミット(整理対象外)
- `boat/site` 等と `app/` 配下の画面コピーの有無は未精査(次回、運用部で確認)
