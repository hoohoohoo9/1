#!/usr/bin/env bash
# 릴스1: turn one photo into a 1080x1920 reel (3x3 tiles fade in, order 1,5,3,7,6,8,2,4,9).
# Usage: scripts/reels1.sh <photo> [output.mp4]
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <photo> [output.mp4]" >&2
  exit 1
fi

SRC="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT"

NAME="$(basename "${SRC%.*}" | tr -c 'A-Za-z0-9_-' '_' | sed 's/_*$//')"
[ -n "$NAME" ] || NAME="photo"
OUT="${2:-out/reels1-$NAME.mp4}"

# Rotate per EXIF (phone photos) and shrink to a sensible size.
mkdir -p public/reels1 out
convert "$SRC" -auto-orient -resize '2000x2000>' -quality 90 "public/reels1/$NAME.jpg"
W="$(identify -format '%w' "public/reels1/$NAME.jpg")"
H="$(identify -format '%h' "public/reels1/$NAME.jpg")"

cat > "out/reels1-$NAME.props.json" <<JSON
{"photo": "reels1/$NAME.jpg", "photoWidth": $W, "photoHeight": $H}
JSON

[ -d node_modules ] || npm install

# Cloud sessions can't download Remotion's browser; use the preinstalled one there.
BROWSER=()
HS="/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
if [ ! -x "$HS" ]; then
  HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
fi
[ -n "${HS:-}" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")

npx remotion render Reels1 "$OUT" --props="out/reels1-$NAME.props.json" "${BROWSER[@]}"
echo "Done: $PROJECT/$OUT (${W}x${H} photo)"
