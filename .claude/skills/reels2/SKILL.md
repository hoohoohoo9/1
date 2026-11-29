---
name: reels2
description: "릴스2" — make an Instagram Reel (1080×1920 mp4, 7 s) from exactly three photos or videos stacked top / middle / bottom; all three start blurred and turn sharp together within 3 s. Use whenever the user says "릴스2", "릴스2로 만들어줘" or similar with photos/videos attached.
---

# 릴스2

The user's own name for this recipe. They attach three photos or videos (any mix) and
say "릴스2로 만들어줘". Make the video and send it back. Don't ask questions first.

## What it looks like (agreed with the user, don't change unprompted)

- 1080×1920, 30 fps, **7 seconds total**, no sound (videos are muted).
- The frame is split into **three stacked panels**, each 1080×640:
  ```
  ┌─────────┐
  │  1st    │  top
  ├─────────┤
  │  2nd    │  middle
  ├─────────┤
  │  3rd    │  bottom
  └─────────┘
  ```
  in the order the user attached them. Each fills its panel (cover; edges cropped). No gaps or black areas.
- All three start **blurred at the same time** and become the sharp original **within 3 seconds**
  (gentle ease-in-out; a slight 1.15 → 1 zoom hides the blur edges). Then they stay sharp until 7 s.
- Videos play from their start while this happens.
- Quality: near-lossless render (PNG frames, CRF 1), then a single final H.264 CRF 12 encode.

## How to make it

1. Find the three attachments' paths (uploads are under `/root/.claude/uploads/...`, listed in order).
   If the user sent more or fewer than three, ask which three go top / middle / bottom.
2. Run from the repo:
   ```bash
   my-video/scripts/reels2.sh <top> <middle> <bottom>
   ```
   Output: `my-video/out/reels2-<timestamp>.mp4`. It fixes phone rotation for photos, copies
   videos as they are, and renders composition `Reels2` (`my-video/src/Reels2.tsx`).
   In cloud sessions it uses the preinstalled headless Chromium.
3. Check 2–3 frames with ffmpeg (start blurred, sharp by 3 s, no black areas).
4. Send the mp4 (SendUserFile, display "attach"). Reply in Korean, short and plain.

One-off changes (timing, blur strength, etc.) apply to that video only unless the user says
they should become the new 릴스2; then update `Reels2.tsx`, the script and this file.
