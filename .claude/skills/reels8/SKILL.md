---
name: reels8
description: "릴스8" — make an Instagram Reel (1080×1920 mp4, 15 s) of five stacked rows (1080×384 each) cut from the user's videos of one landmark: rows 1,4 from one clip, rows 2,5 from another, row 3 a frozen frame with the landmark exactly centred. Every moving row plays forward once at its own speed so it ends exactly at 15 s; rows sharing a clip start at different points. Use whenever the user says "릴스8", "릴스8로 만들어줘" or similar with videos attached.
---

# 릴스8

The user's own name for this recipe (saved 2026-12-06 from the Budapest parliament reel).
They send videos of the same place (walk-past / hyperlapse style) and say "릴스8로 만들어줘".

## What it looks like (agreed, don't change unprompted)

- 1080×1920, 30 fps, **15 s total**, no sound, no text unless asked.
- Five stacked rows, each 1080×384:
  ```
  1  clip A, from its start
  2  clip B, from its start
  3  FROZEN frame, landmark exactly in the centre
  4  clip A, from a later start point (e.g. +3 s)
  5  clip B, from a later start point (e.g. +2 s)
  ```
- **Forward playback only, never reversed, never looping.** Each row's speed is set on its own so
  it runs from its start point to the clip's last frame in exactly 15 s (slower rows blend
  neighbouring frames for smooth motion; no invented pixels). The user explicitly rejected
  back-and-forth (boomerang) playback.
- **Whole landmark visible in every row** (spire tip to base), and the landmark should look about
  the same size in all rows. No blurred side bars (the user rejected those).
- **Row 3 must be exactly centred** on the landmark (check with a centre line on a frame). If no
  frame of clips A/B has it centred, use a frozen frame from another clip of the same place that does.
- If the user asks for which clip goes in which row or where rows start, follow that.

## Quality (the user insists)
- Crop straight from the originals; prefer scaling DOWN (Lanczos). One final H.264 encode
  (CRF 8, slow, aq-mode 3, BT.709 tags).
- If a clip is too small to fill a row at the same size (e.g. 750 px wide), enlarging is the only
  way to match sizes; the user accepted that for rows 1,4, but tell them and ask for a bigger
  original if they have one.
- Check: frame count 450; compare a frame against the source crop (the Budapest build matched at ~42 dB).

## How to make it

```bash
my-video/scripts/rows_mix.py A.mp4 B.mp4 OUT.mp4 \
  --a-scale 1.7 --a-top 158 --a-cx 318 \          # clip A placement (scale >1 only if A is small)
  --b-scale 0.56 --b-top 290 \                    # clip B placement (scale <=1)
  --a2-start 3 --b2-start 2 \                     # later start points for rows 4 and 5 (seconds)
  --still-src C.mp4 --still-frame 169 --still-cx 1080 --still-top 566   # centred frozen row
```
Find placements by looking at gridded frames; find the centred frame by tracking the dome
(`scripts/five_rows.py`'s `track()`, or template matching). Then make a contact sheet of a few
moments, send the mp4 (SendUserFile, attach), and reply in Korean, short and plain, with a table of
each row's clip, start point and speed.

Budapest reference build: A = `..._4.mp4` (750×720), B = `..._3.mp4` (2160×1710),
frozen row from `..._2.mp4` frame 169.
