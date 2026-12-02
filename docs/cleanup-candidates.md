# ファイル整理の洗い出し(2026-12-02、削除は未実施・承認待ち)
## 重複・ステージング用コピーの候補
- 明確な重複・ステージング用コピーは見つからず。意図的な二重は以下(削除不要の見込み)
  - `keiba/data/forward.json`(記録の元)と `keiba/site/forward.json`(答え合わせ後の公開用)
  - `boat/site/pre*.json` / `live*.json`(生成物。Flyは GitHub raw から読む)
- 要確認: `pine/`(旧1時間足版、本体とは別物)、`pachinko/`(CLAUDE.mdに記載なし)、`docs/ci-test-failure-2026-11.md`(解決済みなら docs/archive/ へ)
## アーカイブ先
- 完了済みの依頼・古い引き継ぎ: `memos/archive/`、古い文書: `docs/archive/`
## 承認が必要
上記「要確認」の移動・削除は、うみ/オーナーの承認後に実施。
