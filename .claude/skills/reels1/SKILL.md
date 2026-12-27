---
name: reels1
description: "릴스1" — turn the user's photos into an Instagram Reel (1080×1920 mp4). The first photo is split into 3×3 tiles that fade in smoothly in the order 1,5,3,7,6,8,2,4,9 over a blurred copy of itself, optionally with a caption (e.g. "Okinawa") in a slanted thin serif; any further photos follow at 1 second each. Use whenever the user says "릴스1", "릴스1로 만들어줘", "릴스1 해줘" or similar with photos attached.
---

# 릴스1

The user's own name for this recipe. They attach photos (one or many), maybe name a
caption, and say "릴스1로 만들어줘". Make the video and send it back. The recipe is
fixed, so don't ask questions first, except the one case under "Which photo is which".

## What it looks like (agreed with the user, don't change unprompted)

**Part 1: the tile reveal (about 6.8 s)**
- 1080×1920, 30 fps, no sound. The photo fills the whole frame (cover; edges may be cropped). Never black bars or empty black areas.
- Background from the first frame: the same photo, heavily blurred and dimmed.
- The photo is split into 3×3 tiles numbered
  ```
  1 2 3
  4 5 6
  7 8 9
  ```
  and they appear in the order **1, 5, 3, 7, 6, 8, 2, 4, 9**, one starting every 0.55 s.
- Each tile fades in softly (about 2.2 s, blurry → sharp, gentle ease-in-out). Tiles overlap in time and have feathered edges, so it flows; no hard "딱 딱" pops and no visible seams.
- Part 1 ends about 0.3 s after the last tile is fully in (fixed length 6.77 s). No long hold.

**Caption (only if the user gives one, e.g. "Okinawa")**
- Font: Cormorant Garamond Italic, weight 400 (file in `my-video/public/fonts/`), white, soft shadow.
- Size 133 px. The line stays level; the letters lean an extra 10° (skewX), like a stronger italic. Not a rotated line.
- Opacity 75% when fully in.
- Position: horizontally centred, vertically on the line between tile rows 1-2-3 and 4-5-6 (one third down).
- Fades in from 0.4 s to 2.4 s (blur → sharp, letters drawing together, rising slightly), stays until part 1 ends. Not shown on the extra photos.

**Part 2: extra photos (only if more than one photo was given)**
- Each extra photo is shown for exactly 1 second, hard cut, in the order the user attached them, each filling 1080×1920 (cover crop).

**Quality**
- The user cares about quality loss. The tile part is rendered with lossless PNG frames, the photos come straight from the originals, and the video is compressed only once, at the end (H.264 CRF 12). Don't add extra compression steps.

## Which photo is which

- One photo: it is the tile-reveal photo; no part 2.
- Several photos in one message: the **first** is the tile-reveal photo, the rest are part 2 in order.
- If the user already named the tile photo earlier (e.g. "use the alley photo from before for the 9 tiles"), follow that. Only if it is really unclear which photo should be the tile reveal, ask that one question.

## How to make it

1. Find the attached photos' paths (uploads are saved under `/root/.claude/uploads/...`; the message lists them in order).
2. Run from the repo:
   ```bash
   my-video/scripts/reels1.sh [-c "Okinawa"] <tile-photo> [extra-photo ...]
   ```
   Output: `my-video/out/reels1-<name>.mp4`. The script fixes phone rotation (EXIF),
   installs packages if needed, renders composition `Reels1`, and joins the extra photos.
   In cloud sessions it uses the preinstalled headless Chromium, because Remotion's own browser download is blocked.
3. Check it: grab 2–3 frames with ffmpeg and look at them (no black areas, caption readable and placed right, photos in order).
4. Send the mp4 to the user (SendUserFile, display "attach"). Reply in Korean, short and plain: the user is not technical.

The look lives in `my-video/src/PointReveal.tsx` (`style: "grid"`, `Caption`) and the defaults on
the `Reels1` composition in `my-video/src/Root.tsx`. If the user asks for a one-off change
(speed, order, caption style, etc.), make it for that video only, unless they say it should
become the new 릴스1. In that case, update the code defaults, the script and this file.
