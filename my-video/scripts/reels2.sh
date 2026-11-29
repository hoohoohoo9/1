#!/usr/bin/env bash
# 릴스2: three photos/videos stacked top / middle / bottom in a 1080×1920 reel.
# All start blurred and turn sharp within 3 s; 7 s total. Videos are muted.
#
# Usage: scripts/reels2.sh [-o OUT.mp4] <top> <middle> <bottom>
set -euo pipefail

OUT=""
while getopts "o:" opt; do
  case "$opt" in
    o) OUT="$OPTARG" ;;
    *) echo "Usage: $0 [-o OUT.mp4] <top> <middle> <bottom>" >&2; exit 1 ;;
  esac
done
shift $((OPTIND - 1))
if [ $# -ne 3 ]; then
  echo "Usage: $0 [-o OUT.mp4] <top> <middle> <bottom>  (exactly 3 photos or videos)" >&2
  exit 1
fi

abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
SRCS=("$(abs "$1")" "$(abs "$2")" "$(abs "$3")")

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
[ -n "$OUT" ] && OUT="$(cd "$(dirname "$OUT")" 2>/dev/null && pwd)/$(basename "$OUT")" || true
cd "$PROJECT"

STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="${OUT:-$PROJECT/out/reels2-$STAMP.mp4}"
WORK="$PROJECT/out/reels2-$STAMP.work"
mkdir -p "$WORK" public/reels2 out

ITEMS=()
for i in 0 1 2; do
  f="${SRCS[$i]}"
  ext="$(echo "${f##*.}" | tr 'A-Z' 'a-z')"
  case "$ext" in
    mp4|mov|m4v|webm|mkv|avi|3gp)
      name="$STAMP-$((i + 1)).$ext"
      cp "$f" "public/reels2/$name"
      ITEMS+=("reels2/$name" video) ;;
    *)
      name="$STAMP-$((i + 1)).jpg"
      # Fix phone rotation (EXIF), keep plenty of resolution.
      convert "$f" -auto-orient -resize '2560x2560>' -quality 95 "public/reels2/$name"
      ITEMS+=("reels2/$name" image) ;;
  esac
done

node -e '
const a = process.argv.slice(1);
const items = [];
for (let i = 0; i < a.length; i += 2) items.push({ src: a[i], type: a[i + 1] });
process.stdout.write(JSON.stringify({ items }));
' "${ITEMS[@]}" > "$WORK/props.json"

[ -d node_modules ] || npm install

# Cloud sessions can't download Remotion's browser; use the preinstalled one there.
BROWSER=()
HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
[ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")

# Near-lossless render, then a single high-quality encode.
npx remotion render Reels2 "$WORK/reel.mp4" --props="$WORK/props.json" \
  --image-format=png --crf=1 --muted "${BROWSER[@]}"
ffmpeg -loglevel error -y -i "$WORK/reel.mp4" -an -c:v libx264 -profile:v high -crf 12 -preset slow \
  -tune film -x264-params keyint=60 -pix_fmt yuv420p -movflags +faststart "$OUT"

echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
