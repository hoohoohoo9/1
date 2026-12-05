#!/usr/bin/env bash
# 릴스2: photos/videos stacked in a 1080×1920 reel (3 thirds by default, -p 2 for halves).
# All start blurred and turn sharp within 3 s; that part is 7 s. Videos are muted.
# Any further photos are then shown 1 second each (like 릴스1).
#
# Usage: scripts/reels2.sh [-p 2|3] [-d SECONDS] [-c CAPTION] [-o OUT.mp4] <panel-1> <panel-2> [<panel-3>] [extra-photo ...]
#   Defaults (agreed 릴스2): 2 panels, 5 s panel part, extra photos 0.7 s each.
#   -p  2 or 3 panels   -d  length of the panel part   -c  caption in the 릴스1 style
#   -s  seconds each extra photo is shown
set -euo pipefail

OUT=""
PANELS=2
DUR=5
CAPTION=""
SEC=0.7
while getopts "p:d:c:s:o:" opt; do
  case "$opt" in
    s) SEC="$OPTARG" ;;
    d) DUR="$OPTARG" ;;
    c) CAPTION="$OPTARG" ;;
    p) PANELS="$OPTARG" ;;
    o) OUT="$OPTARG" ;;
    *) echo "Usage: $0 [-o OUT.mp4] <top> <middle> <bottom> [extra-photo ...]" >&2; exit 1 ;;
  esac
done
shift $((OPTIND - 1))
case "$PANELS" in 2|3) ;; *) echo "-p must be 2 or 3" >&2; exit 1 ;; esac
if [ $# -lt "$PANELS" ]; then
  echo "Usage: $0 [-p 2|3] [-o OUT.mp4] <panels...> [extra-photo ...]  (at least $PANELS files)" >&2
  exit 1
fi

abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
SRCS=()
for ((k = 0; k < PANELS; k++)); do SRCS+=("$(abs "$1")"); shift; done
EXTRAS=()
for f in "$@"; do EXTRAS+=("$(abs "$f")"); done

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
[ -n "$OUT" ] && OUT="$(cd "$(dirname "$OUT")" 2>/dev/null && pwd)/$(basename "$OUT")" || true
cd "$PROJECT"

STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="${OUT:-$PROJECT/out/reels2-$STAMP.mp4}"
WORK="$PROJECT/out/reels2-$STAMP.work"
mkdir -p "$WORK" public/reels2 out

ITEMS=()
for ((i = 0; i < PANELS; i++)); do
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
const [dur, caption, ...a] = process.argv.slice(1);
const items = [];
for (let i = 0; i < a.length; i += 2) items.push({ src: a[i], type: a[i + 1] });
process.stdout.write(JSON.stringify({ items, caption, durationSeconds: +dur }));
' "$DUR" "$CAPTION" "${ITEMS[@]}" > "$WORK/props.json"

[ -d node_modules ] || npm install

# Cloud sessions can't download Remotion's browser; use the preinstalled one there.
BROWSER=()
HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
[ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")

# Near-lossless render, then a single high-quality encode.
rm -rf "$WORK/frames"
npx remotion render Reels2 "$WORK/frames" --sequence --props="$WORK/props.json" \
  --image-format=png "${BROWSER[@]}"

# Extra photos: rotate, fill 1080×1920 (crop edges), lossless PNG.
n=0
for f in "${EXTRAS[@]}"; do
  n=$((n + 1))
  convert "$f" -auto-orient -colorspace sRGB -filter Lanczos -resize '1080x1920^' \
    -gravity center -extent 1080x1920 "$WORK/$n.png"
done

# Single high-quality encode, accurate RGB→BT.709 conversion and colour tags so phones show true colours.
ENC=(-an -c:v libx264 -profile:v high -crf 10 -preset slow -tune film -x264-params keyint=60
  -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart)
CONV="scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
REEL=(-framerate 30 -pattern_type glob -i "$WORK/frames/*.png")
if [ "$n" -gt 0 ]; then
  ffmpeg -loglevel error -y "${REEL[@]}" -framerate "1/$SEC" -i "$WORK/%d.png" -filter_complex \
    "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[a][b]concat=n=2:v=1:a=0,$CONV,format=yuv420p[v]" \
    -map "[v]" "${ENC[@]}" "$OUT"
else
  ffmpeg -loglevel error -y "${REEL[@]}" -vf "$CONV,format=yuv420p" "${ENC[@]}" "$OUT"
fi

echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s, $n extra photos)"
