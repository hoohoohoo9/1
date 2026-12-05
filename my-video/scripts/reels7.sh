#!/usr/bin/env bash
# 릴스7: photos pop onto a pile (column, slight random sideways offsets) behind a big yellow
# word on white, then come off in the same order. 1080×1920, single HQ encode.
# Usage: scripts/reels7.sh [-o OUT.mp4] [-c WORD] photo ...   (photos in pile order)
set -euo pipefail
OUT=""; WORD="PORTO"
while getopts "o:c:" opt; do case "$opt" in o) OUT="$OPTARG" ;; c) WORD="$OPTARG" ;; *) exit 1 ;; esac; done
shift $((OPTIND - 1))
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
[ -n "$OUT" ] && OUT="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")" || true
STAMP="$(date +%Y%m%d-%H%M%S)"; OUT="${OUT:-$PROJECT/out/reels7-$STAMP.mp4}"
WORK="$PROJECT/out/reels7-$STAMP.work"; PUB="$PROJECT/public/reels7/$STAMP"; mkdir -p "$WORK" "$PUB"
cd "$PROJECT"
N=$#; TW=560; TH=420   # tile: 4:3 landscape crop
i=0; ITEMS="["
for f in "$@"; do
  convert "$f" -auto-orient -colorspace sRGB -filter Lanczos -resize "${TW}x${TH}^" -gravity center -extent "${TW}x${TH}" "$PUB/p$i.png"
  # rows go down the screen; x wobbles around the centre (repeatable pseudo-random)
  read -r X Y < <(awk -v i="$i" -v n="$N" -v tw="$TW" -v th="$TH" 'BEGIN{
    srand(7 + i*13); top=250; bot=1920-250-th; y=top + (n>1 ? i*(bot-top)/(n-1) : 0);
    x=(1080-tw)/2 + (rand()*2-1)*200; printf "%d %d\n", x, y }')
  [ "$i" -gt 0 ] && ITEMS+=","
  ITEMS+="{\"src\":\"reels7/$STAMP/p$i.png\",\"x\":$X,\"y\":$Y,\"w\":$TW,\"h\":$TH}"
  i=$((i + 1))
done
ITEMS+="]"
node -e 'const [p,w]=process.argv.slice(1);process.stdout.write(JSON.stringify({photos:JSON.parse(p),text:w}))' "$ITEMS" "$WORD" > "$WORK/props.json"
BROWSER=(); HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
[ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")
npx remotion render Reels7 "$WORK/frames" --sequence --image-format=png --props="$WORK/props.json" "${BROWSER[@]}" >/dev/null
ffmpeg -loglevel error -y -framerate 30 -pattern_type glob -i "$WORK/frames/*.png" \
  -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" \
  -an -c:v libx264 -profile:v high -crf 10 -preset slow -tune film -x264-params keyint=60 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart "$OUT"
echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s, $N photos)"
