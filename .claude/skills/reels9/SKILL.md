---
name: reels9
description: "릴스9" — make an Instagram Reel (1080×1920 mp4, 16.75 s) from 5 photos/videos in edge-to-edge rounded panels that regroup: all 5 rows (2 s) → items 1+2 (2 s) → item 3 alone (2 s) → items 4+5 (2 s) → each item alone for 1.75 s, over a blurred background of the same pictures. Use whenever the user says "릴스9", "릴스9로 만들어줘" or similar with photos/videos attached.
---

# 릴스9

The user's own name for this recipe (saved 2026-12-06 from the Braies lake reel). They attach
photos/videos, say which goes in which row and which part of each to show, and say "릴스9로 만들어줘".

## What it looks like (agreed, don't change unprompted)

- 1080×1920, 30 fps, no sound, no text unless asked. **16.75 s.**
- **Panels fill the screen edge to edge (no margins, no gaps) with rounded corners (radius 40)**;
  the tiny corner wedges show the blurred background.
- **Background: the same pictures, blurred and slightly dimmed** (not plain white/black).
- Timeline:
  | time | panels |
  |---|---|
  | 0–2 s | rows 1–5 (5 stacked, 1080×384 each) |
  | 2–4 s | rows 1, 2 (2 stacked, 1080×960) |
  | 4–6 s | row 3 alone (full screen) |
  | 6–8 s | rows 4, 5 (2 stacked) |
  | 8–16.75 s | each item alone, 1.75 s each, in the order the user wants (Braies: 1,2,3,5,4 so the video is last) |
- Each item has a focus point (vertical position, fraction of its height) so the chosen part
  (rock face, boat, lake…) stays in view at every panel size. A different focus can be set for
  the 5-row first scene only (e.g. "lake fills about half of row 4").
- Videos play forward at normal speed and only advance while on screen.

## Quality
- Crops come straight from the originals, resized once with Lanczos; one final H.264 encode
  (CRF 8, slow, aq-mode 3, BT.709). Portrait 1080×1920 phone videos need no enlarging. If a
  source is smaller than its panel the script prints a note: tell the user and ask for a bigger original.

## How to make it

```bash
my-video/scripts/reels9.py OUT.mp4 --tight --bg blur --singles 1,2,3,5,4 \
  "rock.jpg@0.45" "trees_boat.jpg@0.62" "boats.jpg@0.67" "lake.MOV@0.45;0.5" "hotel.jpg@0.68"
```
`item@cy[,cx][;cy5]`: cy/cx = focus (0–1), cy5 = focus for the 5-row scene only.
Options for one-off changes: `--each` seconds per single (1.75), `--group` seconds per group scene (2),
`--bg white|black|blur`, drop `--tight` for the earlier look with margins (24) and gaps (16).

Look at gridded frames of each item to pick focus points. After rendering, make a contact
sheet at ~1, 3, 5, 7 s and a couple of singles, send the mp4 (SendUserFile, attach), and reply
in Korean, short and plain, with a table of rows and the timeline.

Braies reference build: rows = d1ef7b20 (rock, 0.45), 4de63eac (boat through trees, 0.62),
98557221 (boats, 0.67), b35d186e.MOV (mountain + lake video, 0.45; 5-row 0.5), e0537e7b (hotel, 0.68).
