#!/usr/bin/env bash
# 릴스1: main photo → 3×3 tiles fade in (order 1,5,3,7,6,8,2,4,9) over a blurred copy,
# optional caption, then any extra photos shown 1 second each. 1080×1920, high quality.
#
# Usage: scripts/reels1.sh [-c CAPTION] [-o OUT.mp4] <main-photo> [extra-photo ...]
set -euo pipefail

CAPTION=""
OUT=""
while getopts "c:o:" opt; do
  case "$opt" in
    c) CAPTION="$OPTARG" ;;
    o) OUT="$OPTARG" ;;
    *) echo "Usage: $0 [-c CAPTION] [-o OUT.mp4] <main-photo> [extra-photo ...]" >&2; exit 1 ;;
  esac
done
shift $((OPTIND - 1))
if [ $# -lt 1 ]; then
  echo "Usage: $0 [-c CAPTION] [-o OUT.mp4] <main-photo> [extra-photo ...]" >&2
  exit 1
fi

abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
MAIN="$(abs "$1")"; shift
EXTRAS=()
for f in "$@"; do EXTRAS+=("$(abs "$f")"); done

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT"
[ -n "$OUT" ] && OUT="$(cd "$(dirname "$OUT")" 2>/dev/null && pwd)/$(basename "$OUT")" || true

NAME="$(basename "${MAIN%.*}" | tr -c 'A-Za-z0-9_-' '_' | sed 's/_*$//')"
[ -n "$NAME" ] || NAME="photo"
OUT="${OUT:-$PROJECT/out/reels1-$NAME.mp4}"
WORK="$PROJECT/out/reels1-$NAME.work"
rm -rf "$WORK"; mkdir -p "$WORK" public/reels1 out

# 1) Main photo: fix phone rotation (EXIF), keep plenty of resolution.
convert "$MAIN" -auto-orient -resize '2560x2560>' -quality 95 "public/reels1/$NAME.jpg"
W="$(identify -format '%w' "public/reels1/$NAME.jpg")"
H="$(identify -format '%h' "public/reels1/$NAME.jpg")"
node -e 'const [p,w,h,c]=process.argv.slice(1);process.stdout.write(JSON.stringify({photo:p,photoWidth:+w,photoHeight:+h,caption:c}))' \
  "reels1/$NAME.jpg" "$W" "$H" "$CAPTION" > "$WORK/props.json"

[ -d node_modules ] || npm install

# Cloud sessions can't download Remotion's browser; use the preinstalled one there.
BROWSER=()
HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
[ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")

# 2) Render the tile part near-lossless (PNG frames, CRF 1) so the final encode is the only lossy step.
npx remotion render Reels1 "$WORK/reel.mp4" --props="$WORK/props.json" \
  --image-format=png --crf=1 "${BROWSER[@]}"

# 3) Extra photos: rotate, fill 1080×1920 (crop edges), lossless PNG.
i=0
for f in "${EXTRAS[@]}"; do
  i=$((i + 1))
  convert "$f" -auto-orient -colorspace sRGB -filter Lanczos -resize '1080x1920^' \
    -gravity center -extent 1080x1920 "$WORK/$i.png"
done

# 4) One final high-quality encode.
ENC=(-c:v libx264 -profile:v high -crf 12 -preset slow -tune film -x264-params keyint=60 -pix_fmt yuv420p -movflags +faststart)
if [ "$i" -gt 0 ]; then
  ffmpeg -loglevel error -y -i "$WORK/reel.mp4" -framerate 1 -i "$WORK/%d.png" -filter_complex \
    "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]" \
    -map "[v]" "${ENC[@]}" "$OUT"
else
  ffmpeg -loglevel error -y -i "$WORK/reel.mp4" "${ENC[@]}" "$OUT"
fi

echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s, ${#EXTRAS[@]} extra photos)"
