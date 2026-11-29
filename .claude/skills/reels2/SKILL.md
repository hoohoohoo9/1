---
name: reels2
description: "릴스2" — make an Instagram Reel (1080×1920 mp4): two or three photos or videos stacked (halves or thirds) start blurred and turn sharp together within 3 s (7 s), then any other photos follow at 1 second each. Use whenever the user says "릴스2", "릴스2로 만들어줘" or similar with photos/videos attached.
---

# 릴스2

The user's own name for this recipe. They attach photos or videos and say "릴스2로 만들어줘",
usually naming which three go in the first frame by position in their message
(e.g. "첫 프레임은 7, 12, 3번째 사진" = 7th on top, 12th in the middle, 3rd at the bottom).
Make the video and send it back.

## What it looks like (agreed with the user, don't change unprompted)

- 1080×1920, 30 fps, **7 seconds total**, no sound (videos are muted).
- The frame is split into stacked panels: **two halves (1080×960 each)** or **three thirds
  (1080×640 each)**, whichever the user asks for. Latest choice (2026-11-29): two halves.
  Three thirds look like this:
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
  (gentle ease-in-out). **No zoom in or out**: the framing never moves; the blur uses an
  edge-duplicating SVG filter so panel edges stay solid. Then they stay sharp until 7 s.
- Videos play from their start while this happens.
- **Panel part length:** 7 s by default; the user may ask to cut it shorter (they cut it to 5 s
  for the Cassis reel). Pass `-d SECONDS`.
- **Caption (only if the user gives one, e.g. "Cassis"):** exactly the 릴스1 caption: Cormorant
  Garamond Italic 400, white, 133 px, level line with letters leaning an extra 10°, 75% opacity,
  centred one third down the frame, fades in 0.4–2.4 s, only during the panel part. Pass `-c TEXT`.
- **Per-photo time:** 1 s by default; the user asked for 0.7 s for the Cassis reel. Pass `-s SECONDS`.
- **Mixing:** the user dislikes similar photos back to back (e.g. several big-sky or harbour shots
  in a row). When asked to mix, order the extra photos so sky-heavy, little-sky and in-between shots
  alternate and the same subject (harbour, market, castle, square) is a few photos apart.
- **After the panel part:** every other attached photo, in the order attached (skipping the three
  used above), is shown for exactly 1 second each, hard cut, filling 1080×1920 (cover crop),
  same as 릴스1's part 2.
- Quality: near-lossless render (PNG frames, CRF 1), then a single final H.264 CRF 12 encode.

## How to make it

1. Find the attachments' paths (uploads are under `/root/.claude/uploads/...`, listed in order).
   Panels: the ones the user named, in the order they named them (top first).
   If they didn't say which go in the first frame (or whether 2 or 3), ask that one question.
2. Run from the repo:
   ```bash
   my-video/scripts/reels2.sh -p 2 [-d 5] [-s 0.7] [-c "Cassis"] <top> <bottom> [other photos ...]
   my-video/scripts/reels2.sh -p 3 <top> <middle> <bottom> [other photos ...]
   ```
   Output: `my-video/out/reels2-<timestamp>.mp4`. It fixes phone rotation for photos, copies
   videos as they are, and renders composition `Reels2` (`my-video/src/Reels2.tsx`).
   In cloud sessions it uses the preinstalled headless Chromium.
3. Check 2–3 frames with ffmpeg (start blurred, sharp by 3 s, no black areas).
4. Send the mp4 (SendUserFile, display "attach"). Reply in Korean, short and plain.

One-off changes (timing, blur strength, etc.) apply to that video only unless the user says
they should become the new 릴스2; then update `Reels2.tsx`, the script and this file.
