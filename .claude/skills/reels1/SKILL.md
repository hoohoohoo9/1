---
name: reels1
description: "릴스1" — turn a photo the user gives into an Instagram Reel (1080×1920 mp4) where the photo is split into 3×3 tiles that fade in smoothly in the order 1,5,3,7,6,8,2,4,9 over a blurred copy of the photo. Use whenever the user says "릴스1", "릴스1로 만들어줘", "릴스1 해줘" or similar with a photo attached.
---

# 릴스1

The user's own name for this recipe. They attach a photo and say "릴스1로 만들어줘".
Make the video and send it back. Don't ask questions first; the recipe is fixed.

## What it looks like (agreed with the user, don't change unprompted)

- 1080×1920, 30 fps, about 10 seconds, no sound, no text or labels.
- The photo fills the whole frame (cover; edges may be cropped). Never black bars or empty black areas.
- Background from the first frame: the same photo, heavily blurred and dimmed.
- The photo is split into 3×3 tiles numbered
  ```
  1 2 3
  4 5 6
  7 8 9
  ```
  and they appear in the order **1, 5, 3, 7, 6, 8, 2, 4, 9**.
- Each tile fades in softly (about 2.2 s, blurry → sharp, gentle ease-in-out). Tiles overlap in time and have feathered edges, so it flows; no hard "딱 딱" pops and no visible seams.
- Ends on the full sharp photo, held for 2 s.

## How to make it

1. Find the attached photo's path (uploads are saved under `/root/.claude/uploads/...`; the message says where).
2. Run from the repo:
   ```bash
   my-video/scripts/reels1.sh <photo-path>
   ```
   It fixes phone rotation (EXIF), copies the photo to `my-video/public/reels1/`,
   installs packages if needed, and renders composition `Reels1` to
   `my-video/out/reels1-<name>.mp4`. In cloud sessions it uses the preinstalled
   headless Chromium because Remotion's own browser download is blocked.
3. Check it: grab 2–3 frames with ffmpeg and look at them (no black areas, order looks right).
4. Send the mp4 to the user (SendUserFile, display "attach"). Reply in Korean, short and plain:
   the user is not technical.

The look lives in `my-video/src/PointReveal.tsx` (`style: "grid"`) and the defaults on the
`Reels1` composition in `my-video/src/Root.tsx`. If the user asks for a one-off change
(speed, order, etc.), pass it through a props file to that render instead of changing
the `Reels1` defaults, unless they say the change should become the new 릴스1.
