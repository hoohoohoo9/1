---
name: reels7
description: "릴스7" — make an Instagram Reel (1080×1920 mp4): on a white page with a big red condensed word (e.g. a city name "PORTO"), the user's photos pop onto a pile one by one, then come off again, then every photo is shown whole (uncropped, original aspect) on white for 1 s each. Use whenever the user says "릴스7", "릴스7로 만들어줘" or similar with photos attached.
---

# 릴스7

The user's own name for this recipe (saved 2026-12-05 from the Porto reel, after a reference reel
the user screen-recorded). They attach photos, give a word (usually the city), and say
"릴스7로 만들어줘". Make it and send it back.

## What it looks like (agreed, don't change unprompted)

**Part 1: the pile (~8.4 s for 20 photos)**
- White background. One big word in the middle: font **Anton** (condensed, bold, free OFL; file in
  `my-video/public/fonts/`), **330 px**, colour **#D93A2B** (muted red), one word per line, always on top.
- Photos are 560×420 (4:3) tiles, cover-cropped, Lanczos from the originals. They pop on one at a time
  (hard cuts, no animation), going down the screen from 150 px to 1920−150−420 px, each nudged
  left/right by up to ±200 px (repeatable pseudo-random), each new one on top.
- Pace: adding is **10% slower** than the base (base = a photo every 5 frames at 30 fps); short pause
  on the full pile; then photos come off in the same order **20% faster** than the base; the word
  stays alone briefly.
- **Order:** mix so similar shots never sit next to each other (day city views, red sunsets, night
  river lights, people, bridges, close-ups). Spread the colours: alternate bright day / dark night.

**Part 2: each photo whole, 1 s each**
- After the pile, every photo in the mixed order, shown **whole: no cropping, original
  aspect ratio**, fitted to 1080 wide, over a **blurred, zoomed copy of the same photo** that fills
  the rest of the frame (no white bands).
- **Pile size: 20 photos** (the user wants the first scene to keep the original count). If more
  photos are sent, the pile uses the first 20 of the mixed order and part 2 shows all of them.
- The user prefers **portrait photos only**; leave out landscape ones unless asked.
- The user explicitly asked for "original size" here; don't crop to fill the screen.

**Quality (the user insists: no quality loss)**
- Everything is built from the originals (EXIF-rotated), resized once with Lanczos, frames rendered
  as PNG, one final H.264 CRF 10 BT.709 encode. Check with PSNR against the prepared PNG (Porto: 43–45 dB).

## How to make it

```bash
my-video/scripts/reels7.sh -c PORTO <photos in mixed order ...> -- <same photos in the same order ...>
```
Defaults are the agreed ones. One-off options: `-k` colour, `-v` adding speed (0.9),
`-r` removing speed (1.2), `-g` top/bottom margin of the pile (150), `-s` seconds per photo in
part 2 (1), `-o` output. Then check a few frames (word readable, pile spread, part 2 uncropped),
send the mp4 (SendUserFile, attach), and reply in Korean, short and plain, listing the order.

One-off changes apply to that video only unless the user says they should become the new 릴스7;
then update `my-video/scripts/reels7.sh`, `my-video/src/Reels7.tsx` and this file.
