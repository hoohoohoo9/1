#!/usr/bin/env bash
# 릴스3: two videos stacked top / bottom (halves) for the first scene, then videos and photos
# in the given order (videos 2.5 s, photos 1 s). 1080×1920, 30 fps, no sound, no effects.
# Everything is cut straight from the originals and encoded once (H.264 CRF 10, BT.709).
#
# Usage: scripts/reels3.sh [-o OUT.mp4] [-d 4] [-v 2.5] [-s 1] <top>[@Y] <bottom>[@Y] [item ...]
#   <top>/<bottom>  videos (or photos) for the first scene. Optional @Y = crop offset in px
#                   inside the 1080×1920 frame (0 = top, 960 = bottom; default 480 = centre).
#                   Or @crop=W:H:X:Y = a zoom: cut that box from the ORIGINAL video's pixels and
#                   fit it to the half (keep W ≥ 1080 so nothing is upscaled; W:H ≈ 9:8).
#   Later items may end in @full (video only): played whole at normal speed.
#   -d  first scene length (default 4)   -v  seconds per video (2.5)   -s  seconds per photo (1)
#   -c  caption on the first scene (릴스1 style)   -y  caption centre in px (960 = between the
#       halves)   -z  caption font size in px (93)
set -euo pipefail

OUT=""; DUR=4; VSEC=2.5; PSEC=1; CAPTION=""; CAPY=960; CAPSIZE=93; FIT=0; CRF=10; PRESET=slow; ENH=""
while getopts "o:d:v:s:c:y:z:fq:e" opt; do
  case "$opt" in
    o) OUT="$OPTARG" ;; d) DUR="$OPTARG" ;; v) VSEC="$OPTARG" ;; s) PSEC="$OPTARG" ;;
    c) CAPTION="$OPTARG" ;; y) CAPY="$OPTARG" ;; z) CAPSIZE="$OPTARG" ;;
    # videos: clean up night footage — denoise, smooth blocky gradients, deepen near-black so
    # compression blotches in shadows disappear. No sharpening (it amplifies shadow blocks).
    e) ENH=",hqdn3d=3:2:6:4,deband=1thr=0.03:2thr=0.03:3thr=0.03:range=20:blur=1,curves=all='0/0 0.045/0.01 0.11/0.085 1/1'" ;;
    f) FIT=1 ;;  # speed each later video up/down so the WHOLE clip fits into -v seconds
    q) CRF="$OPTARG"; PRESET=veryslow ;;  # lower = higher quality (default 10)
    *) echo "Usage: $0 [-o OUT.mp4] [-d 4] [-v 2.5] [-s 1] <top>[@Y] <bottom>[@Y] [item ...]" >&2; exit 1 ;;
  esac
done
shift $((OPTIND - 1))
if [ $# -lt 2 ]; then
  echo "Usage: $0 [-o OUT.mp4] [-d 4] [-v 2.5] [-s 1] <top>[@Y] <bottom>[@Y] [item ...]" >&2
  exit 1
fi

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="${OUT:-$PROJECT/out/reels3-$STAMP.mp4}"
WORK="$PROJECT/out/reels3-$STAMP.work"
mkdir -p "$WORK" "$(dirname "$OUT")"

FPS=30
frames() { awk -v s="$1" -v f="$FPS" 'BEGIN { printf "%d", s * f + 0.5 }'; }
is_video() {
  case "$(echo "${1##*.}" | tr 'A-Z' 'a-z')" in mp4|mov|m4v|webm|mkv|avi|3gp) return 0 ;; *) return 1 ;; esac
}
SC="flags=lanczos+accurate_rnd+full_chroma_int"
TOYUV="scale=out_color_matrix=bt709:out_range=tv:$SC,format=yuv420p"

IN=(); F=""; n=0; png=0

# Photos: fix phone rotation (EXIF), Lanczos to the target size, lossless PNG.
# Sets PNG to the new file's path (no subshell, so the counter keeps counting).
photo_png() { # src w h
  png=$((png + 1)); PNG="$WORK/p$png.png"
  convert "$1" -auto-orient -colorspace sRGB -filter Lanczos -resize "${2}x${3}^" \
    -gravity center -extent "${2}x${3}" "$PNG"
}

# --- first scene: two halves ---
panel() { # spec label secs
  local src="${1%@*}" y=480
  [[ "$1" == *@* ]] && y="${1##*@}"
  if is_video "$src" && [[ "$y" == crop=* ]]; then
    IN+=(-t "$3" -i "$src")
    F+="[$n:v]fps=$FPS,$y,scale=1080:960:force_original_aspect_ratio=increase:$SC,crop=1080:960${ENH},setsar=1,format=yuv420p[$2];"
  elif is_video "$src"; then
    IN+=(-t "$3" -i "$src")
    F+="[$n:v]fps=$FPS,scale=1080:1920:force_original_aspect_ratio=increase:$SC,crop=1080:1920,crop=1080:960:0:$y${ENH},setsar=1,format=yuv420p[$2];"
  else
    # Photos fill the half directly (keeps far more of a landscape shot than cutting a band
    # out of a full-screen crop). @Y, if given, shifts the band like for videos.
    if [[ "$1" == *@* ]]; then
      photo_png "$src" 1080 1920
      convert "$PNG" -crop "1080x960+0+$y" +repage "$PNG"
    else
      photo_png "$src" 1080 960
    fi
    IN+=(-loop 1 -framerate $FPS -t "$3" -i "$PNG")
    F+="[$n:v]$TOYUV,setsar=1[$2];"
  fi
  n=$((n + 1))
}
panel "$1" top "$DUR"; panel "$2" bot "$DUR"; shift 2
if [ -n "$CAPTION" ]; then
  # Transparent caption frames from Remotion, laid over the first scene before the one encode.
  BROWSER=()
  HS="$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1 || true)"
  [ -n "$HS" ] && [ -x "$HS" ] && BROWSER=(--browser-executable="$HS")
  node -e 'const [t,y,z,d]=process.argv.slice(1);process.stdout.write(JSON.stringify({text:t,top:+y,size:+z}))' \
    "$CAPTION" "$CAPY" "$CAPSIZE" > "$WORK/caption.json"
  (cd "$PROJECT" && npx remotion render CaptionOverlay "$WORK/caption" --sequence --image-format=png \
    --frames=0-$(( $(frames "$DUR") - 1 )) --props="$WORK/caption.json" "${BROWSER[@]}" >/dev/null)
  IN+=(-framerate $FPS -pattern_type glob -i "$WORK/caption/*.png"); cap=$n; n=$((n + 1))
  # Blend straight onto the 4:2:0 footage (no extra chroma resampling of the video).
  F+="[top][bot]vstack,format=yuv420p[stk];[$cap:v]format=rgba[cap];"
  F+="[stk][cap]overlay=format=yuv420:eof_action=repeat,format=yuv420p,trim=end_frame=$(frames "$DUR"),setpts=PTS-STARTPTS[s0];"
else
  F+="[top][bot]vstack,format=yuv420p,trim=end_frame=$(frames "$DUR"),setpts=PTS-STARTPTS[s0];"
fi
L="[s0]"; seg=1; nv=0; np=0

# --- the rest, in the given order ---
for item in "$@"; do
  FULL=0; [[ "$item" == *@full ]] && { FULL=1; item="${item%@full}"; }
  if is_video "$item"; then
    SEGSEC="$VSEC"
    if [ "$FULL" = 1 ]; then
      # "<video>@full": the whole clip at normal speed, its own length.
      SEGSEC="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$item")"
      IN+=(-i "$item"); SPEED="tpad=stop_mode=clone:stop_duration=0.2,"
    elif [ "$FIT" = 1 ]; then
      LEN="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$item")"
      IN+=(-i "$item")
      # Retime the whole clip to VSEC (setpts), then sample at the output rate (frames dropped, never blended).
      SPEED="setpts=PTS*$VSEC/$LEN,tpad=stop_mode=clone:stop_duration=0.2,"
    else
      IN+=(-t "$VSEC" -i "$item"); SPEED=""
    fi
    F+="[$n:v]${SPEED}fps=$FPS,scale=1080:1920:force_original_aspect_ratio=increase:$SC,crop=1080:1920${ENH},setsar=1,format=yuv420p,trim=end_frame=$(frames "$SEGSEC"),setpts=PTS-STARTPTS[s$seg];"
    nv=$((nv + 1))
  else
    photo_png "$item" 1080 1920
    IN+=(-loop 1 -framerate $FPS -t "$PSEC" -i "$PNG")
    F+="[$n:v]$TOYUV,setsar=1,trim=end_frame=$(frames "$PSEC"),setpts=PTS-STARTPTS[s$seg];"
    np=$((np + 1))
  fi
  L+="[s$seg]"; n=$((n + 1)); seg=$((seg + 1))
done
F+="${L}concat=n=$seg:v=1:a=0[v]"

ffmpeg -loglevel error -y "${IN[@]}" -filter_complex "$F" -map "[v]" -an -r $FPS \
  -c:v libx264 -profile:v high -crf $CRF -preset $PRESET -tune film -x264-params keyint=60:aq-mode=3:deblock=-1,-1 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart "$OUT"

echo "Done: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s, $nv videos, $np photos after the first scene)"
