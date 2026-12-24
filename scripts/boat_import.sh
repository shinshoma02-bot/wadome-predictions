#!/bin/sh
# 手動でダウンロードした番組表(b*.lzh)・競走成績(k*.lzh)を取り込んで、予想を作り直し、コミットしてpushする。
# 公式サイトには接続しない。使い方: sh scripts/boat_import.sh ファイル...
set -e
for f in "$@"; do [ -f "$f" ] || { echo "ファイルがありません: $f"; exit 1; }; done
FILES=$(for f in "$@"; do realpath "$f"; done)
cd "$(dirname "$0")/.."
export TZ=Asia/Tokyo
python -m pip install -q -r requirements-boat.txt
python -m boat.cache unpack > /dev/null
IFS='
'
python -m boat.import_files $FILES
unset IFS
# 3場は別々のモデルなので同時に計算する(約3分→1分台)
LOG=$(mktemp -d)
run() { python -c "from boat import model; model.run(venue='$1')" > "$LOG/$1" 2>&1; }
run 15 & P1=$!; run 14 & P2=$!; run 16 & P3=$!
OK=1; for P in $P1 $P2 $P3; do wait "$P" || OK=0; done
[ $OK = 1 ] || { tail -n 15 "$LOG"/*; exit 1; }
python -c "from boat import model; model.write_summary()"
python -m boat.cache pack > /dev/null
git add boat/site/data*.json boat/site/live*.json boat/site/pre*.json boat/site/summary.json boat/data
if git diff --cached --quiet; then echo "変更なし"; else
  git commit -q -m "boat: 手動取り込み $(date '+%F %H:%M')"
  [ "$NO_PUSH" = 1 ] || git push -q origin HEAD:claude/trading-skeleton
fi
