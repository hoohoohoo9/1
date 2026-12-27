#!/usr/bin/env bash
# 릴스5: three vertical columns (360 px wide each) of photos, every photo a 360×640 tile
# (one ninth of the 1080×1920 screen). Columns flow like film: left down, middle up, right down.
# Photos are pre-scaled once (Lanczos, cover crop) and moved by whole pixels per frame,
# so nothing is resampled while moving. One final encode (H.264 CRF 10, BT.709).
#
# Usage: scripts/reels5.sh [-o OUT.mp4] [-t SECONDS] [-v PX_PER_FRAME] -- L1 L2 ... , M1 M2 ... , R1 R2 ...
#   Columns are separated by a lone "," argument.
set -euo pipefail
OUT=""; DUR=10; V=6
while getopts "o:t:v:" opt; do
  case "$opt" in o) OUT="$OPTARG" ;; t) DUR="$OPTARG" ;; v) V="$OPTARG" ;;
  *) echo "Usage: $0 [-o OUT] [-t 10] [-v 6] -- L... , M... , R..." >&2; exit 1 ;; esac
done
shift $((OPTIND - 1)); [ "${1:-}" = "--" ] && shift
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"; WORK="$PROJECT/out/reels5-$STAMP.work"; mkdir -p "$WORK"
OUT="${OUT:-$PROJECT/out/reels5-$STAMP.mp4}"

col=0; k=0; declare -a COLS=("" "" "")
for a in "$@"; do
  if [ "$a" = "," ]; then col=$((col + 1)); continue; fi
  k=$((k + 1))
  convert "$a" -auto-orient -colorspace sRGB -filter Lanczos -resize '360x640^' -gravity center -extent 360x640 "$WORK/t$k.png"
  COLS[$col]="${COLS[$col]} $WORK/t$k.png"
done
[ "$col" = 2 ] || { echo "need exactly 3 columns separated by ," >&2; exit 1; }

FR=$(awk -v d="$DUR" 'BEGIN{printf "%d", d*30+0.5}')
for c in 0 1 2; do
  # strip = the column repeated 3×, so it can flow without running out
  # shellcheck disable=SC2086
  convert ${COLS[$c]} -append "$WORK/col$c.png"
  convert "$WORK/col$c.png" "$WORK/col$c.png" "$WORK/col$c.png" -append "$WORK/strip$c.png"
done
H0=$(identify -format '%h' "$WORK/col0.png"); H1=$(identify -format '%h' "$WORK/col1.png"); H2=$(identify -format '%h' "$WORK/col2.png")
# down = content moves down = window moves up (y decreases); up = y increases.
F="[0:v]crop=360:1920:0:'$H0-$V*n'[a];[1:v]crop=360:1920:0:'$V*n'[b];[2:v]crop=360:1920:0:'$H2-$V*n'[c];"
F+="[a][b][c]hstack=3,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,trim=end_frame=$FR[v]"
ffmpeg -loglevel error -y \
  -loop 1 -framerate 30 -i "$WORK/strip0.png" -loop 1 -framerate 30 -i "$WORK/strip1.png" -loop 1 -framerate 30 -i "$WORK/strip2.png" \
  -filter_complex "$F" -map "[v]" -an -r 30 -c:v libx264 -profile:v high -crf 10 -preset slow -tune film \
  -x264-params keyint=60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart "$OUT"
echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
