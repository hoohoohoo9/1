#!/usr/bin/env bash
# 릴스7: photos pop onto a pile (column, slight random sideways offsets) behind a big yellow
# word on white, then come off in the same order. 1080×1920, single HQ encode.
# Usage: scripts/reels7.sh [-o OUT.mp4] [-c WORD] [-k COLOR] [-v SPEED] [-g GAP] [-s SECS] photo ... [-- after ...]
#   -k word colour   -v speed (0.9 = 10% slower)   -g vertical spread margin px (smaller = more spread)
#   -r speed of photos coming off (1.2 = 20% faster)
#   -x extra Reels7 props as JSON, e.g. '{"stepFrames":3,"outroFrames":60}' 
#   photos after a lone "--" are shown whole (no crop, original aspect) over a blurred copy of
#   themselves, -s seconds each. They can be more/different photos than the pile.
set -euo pipefail
# Defaults = the agreed 릴스7 (Porto, 2026-12-05).
OUT=""; WORD="PORTO"; COLOR="#D93A2B"; SPEED=0.9; RSPEED=1.2; MARGIN=150; PSEC=1
EXTRA="{}"
while getopts "o:c:k:v:r:g:s:x:" opt; do case "$opt" in o) OUT="$OPTARG" ;; c) WORD="$OPTARG" ;; k) COLOR="$OPTARG" ;;
  v) SPEED="$OPTARG" ;; r) RSPEED="$OPTARG" ;; x) EXTRA="$OPTARG" ;; g) MARGIN="$OPTARG" ;; s) PSEC="$OPTARG" ;; *) exit 1 ;; esac; done
shift $((OPTIND - 1))
PILE=(); AFTER=(); seen=0
for a in "$@"; do if [ "$a" = "--" ]; then seen=1; elif [ $seen = 0 ]; then PILE+=("$a"); else AFTER+=("$a"); fi; done
set -- "${PILE[@]}"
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
  read -r X Y < <(awk -v m="$MARGIN" -v i="$i" -v n="$N" -v tw="$TW" -v th="$TH" 'BEGIN{
    srand(7 + i*13); top=m; bot=1920-m-th; y=top + (n>1 ? i*(bot-top)/(n-1) : 0);
    x=(1080-tw)/2 + (rand()*2-1)*200; printf "%d %d\n", x, y }')
  [ "$i" -gt 0 ] && ITEMS+=","
  ITEMS+="{\"src\":\"reels7/$STAMP/p$i.png\",\"x\":$X,\"y\":$Y,\"w\":$TW,\"h\":$TH}"
  i=$((i + 1))
done
ITEMS+="]"
node -e 'const [p,w,c,v,r,x]=process.argv.slice(1);process.stdout.write(JSON.stringify({photos:JSON.parse(p),text:w,color:c,speed:+v,removeSpeed:+r,...JSON.parse(x)}))' "$ITEMS" "$WORD" "$COLOR" "$SPEED" "$RSPEED" "$EXTRA" > "$WORK/props.json"
BROWSER=(); HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
[ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")
npx remotion render Reels7 "$WORK/frames" --sequence --image-format=png --props="$WORK/props.json" "${BROWSER[@]}" >/dev/null
CONV="scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
IN=(-framerate 30 -pattern_type glob -i "$WORK/frames/*.png"); F="[0:v]setsar=1[s0];"; L="[s0]"; k=0
for f in "${AFTER[@]}"; do
  k=$((k + 1))
  # Whole photo (no crop) centred over a blurred, zoomed copy of itself that fills the frame.
  convert "$f" -auto-orient -colorspace sRGB \
    \( -clone 0 -filter Lanczos -resize '1080x1920^' -gravity center -extent 1080x1920 -blur 0x40 -modulate 90 \) \
    \( -clone 0 -filter Lanczos -resize '1080x1920' \) -delete 0 -gravity center -composite "$WORK/a$k.png"
  IN+=(-loop 1 -framerate 30 -t "$PSEC" -i "$WORK/a$k.png")
  F+="[$k:v]setsar=1,trim=end_frame=$(awk -v s="$PSEC" 'BEGIN{printf "%d", s*30+0.5}'),setpts=PTS-STARTPTS[s$k];"; L+="[s$k]"
done
F+="${L}concat=n=$((k + 1)):v=1:a=0,$CONV[v]"
ffmpeg -loglevel error -y "${IN[@]}" -filter_complex "$F" -map "[v]" -r 30 \
  -an -c:v libx264 -profile:v high -crf 10 -preset slow -tune film -x264-params keyint=60 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart "$OUT"
echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s, $N photos)"
