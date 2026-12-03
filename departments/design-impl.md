# 設計・実装部(コードD)
- 役割: `app/`(FastAPI・ランナー・risk・journal)、`.github/workflows/`、`Dockerfile`、`fly.toml`、`tests/` の設計と実装
- 読むもの: CLAUDE.md、memos/MEMO_D.md、docs/deploy-flyio.md
- 守ること: `pytest` を通してから push。`fly.toml` の `[[mounts]]` は消さない。売買ルールは `plan_orders` に集約
- 報告: 何を・どこを変えたか、テスト結果、再デプロイが要るか(コード/画面の変更のみ自動デプロイ)
