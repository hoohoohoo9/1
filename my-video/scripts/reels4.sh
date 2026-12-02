#!/usr/bin/env bash
# 릴스4: for each photo, the whole photo on white with a viewfinder frame (white border + 3×3 grid)
# around the subject, then a quick push to that framed part full screen, then on to the next photo.
# 1080×1920, 30 fps, no sound. Single final encode (H.264 CRF 10, BT.709).
#
# Usage: scripts/reels4.sh [-o OUT.mp4] [-t HOLD] [-p PUSH] [-b BG] <photo>@CX,CY,H [...]
#   CX,CY  centre of the frame as fractions of the photo (0–1, after phone rotation)
#   H      frame height as a fraction of the photo height (the frame is 9:16, like the screen)
#   -t seconds per view (1)   -p seconds per push (0.3)   -b background colour (#ffffff)
set -euo pipefail

OUT=""; HOLD=1; PUSH=0.3; BG="#ffffff"
while getopts "o:t:p:b:" opt; do
  case "$opt" in
    o) OUT="$OPTARG" ;; t) HOLD="$OPTARG" ;; p) PUSH="$OPTARG" ;; b) BG="$OPTARG" ;;
    *) echo "Usage: $0 [-o OUT.mp4] [-t 1] [-p 0.3] [-b #ffffff] <photo>@CX,CY,H [...]" >&2; exit 1 ;;
  esac
done
shift $((OPTIND - 1))
[ $# -ge 1 ] || { echo "Usage: $0 [-o OUT.mp4] <photo>@CX,CY,H [...]" >&2; exit 1; }

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
[ -n "$OUT" ] && OUT="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")" || true
OUT="${OUT:-$PROJECT/out/reels4-$STAMP.mp4}"
WORK="$PROJECT/out/reels4-$STAMP.work"
PUB="$PROJECT/public/reels4/$STAMP"
mkdir -p "$WORK" "$PUB"
cd "$PROJECT"

ITEMS="[]"
k=0
for spec in "$@"; do
  k=$((k + 1))
  src="${spec%@*}"; geo="${spec##*@}"
  IFS=, read -r CX CY BH <<< "$geo"
  # Upright original (phone EXIF rotation), full resolution, lossless working copy.
  convert "$src" -auto-orient -colorspace sRGB "$WORK/o$k.png"
  PW=$(identify -format '%w' "$WORK/o$k.png"); PH=$(identify -format '%h' "$WORK/o$k.png")
  # Frame in original pixels (9:16), kept inside the photo.
  read -r FX FY FW FH < <(awk -v cx="$CX" -v cy="$CY" -v bh="$BH" -v pw="$PW" -v ph="$PH" 'BEGIN{
    h=bh*ph; w=h*9/16; if (w>pw) { w=pw; h=w*16/9 } if (h>ph) { h=ph; w=h*9/16 }
    x=cx*pw-w/2; y=cy*ph-h/2; if (x<0) x=0; if (y<0) y=0; if (x+w>pw) x=pw-w; if (y+h>ph) y=ph-h;
    printf "%d %d %d %d\n", x, y, w, h }')
  if [ "$FW" -lt 1080 ]; then
    echo "note: photo $k frame is ${FW}px wide (<1080), the close-up is enlarged ×$(awk -v w="$FW" 'BEGIN{printf "%.2f",1080/w}')" >&2
  fi
  # Close-up: exact crop → 1080×1920 (Lanczos).
  convert "$WORK/o$k.png" -crop "${FW}x${FH}+${FX}+${FY}" +repage -filter Lanczos -resize '1080x1920!' "$PUB/c$k.png"
  # Whole photo: fitted inside 1080×1920 (Lanczos).
  convert "$WORK/o$k.png" -filter Lanczos -resize '1080x1920' "$PUB/w$k.png"
  WW=$(identify -format '%w' "$PUB/w$k.png"); WH=$(identify -format '%h' "$PUB/w$k.png")
  ITEMS=$(node -e '
    const [items, k, stamp, ww, wh, pw, fx, fy, fw, fh] = process.argv.slice(1);
    const a = JSON.parse(items); const s = +ww / +pw;
    a.push({ wide: `reels4/${stamp}/w${k}.png`, wideW: +ww, wideH: +wh, crop: `reels4/${stamp}/c${k}.png`,
      box: { x: Math.round(fx*s), y: Math.round(fy*s), w: Math.round(fw*s), h: Math.round(fh*s) } });
    process.stdout.write(JSON.stringify(a));' "$ITEMS" "$k" "$STAMP" "$WW" "$WH" "$PW" "$FX" "$FY" "$FW" "$FH")
done
node -e 'const [items,h,p,b]=process.argv.slice(1);process.stdout.write(JSON.stringify({items:JSON.parse(items),holdSeconds:+h,pushSeconds:+p,background:b}))' \
  "$ITEMS" "$HOLD" "$PUSH" "$BG" > "$WORK/props.json"

[ -d node_modules ] || npm install
BROWSER=()
HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
[ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")

npx remotion render Reels4 "$WORK/frames" --sequence --image-format=png --props="$WORK/props.json" "${BROWSER[@]}"
ffmpeg -loglevel error -y -framerate 30 -pattern_type glob -i "$WORK/frames/*.png" \
  -vf "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p" \
  -an -c:v libx264 -profile:v high -crf 10 -preset slow -tune film -x264-params keyint=60 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart "$OUT"
echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s, $k photos)"
