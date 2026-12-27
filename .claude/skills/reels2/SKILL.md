---
name: reels2
description: "릴스2" — make an Instagram Reel (1080×1920 mp4): two photos stacked as top/bottom halves start blurred and turn sharp within 3 s (5 s part, optional caption in the 릴스1 style), then the other photos follow at 0.7 s each, mixed so similar shots never sit together. Use whenever the user says "릴스2", "릴스2로 만들어줘" or similar with photos/videos attached.
---

# 릴스2

The user's own name for this recipe (saved 2026-11-29 from the "Cassis" reel). They attach
photos (or videos), say which go in the first frame, maybe give a caption, and say
"릴스2로 만들어줘". Make the video and send it back.

## What it looks like (agreed with the user, don't change unprompted)

**Part 1: panels (5 s)**
- 1080×1920, 30 fps, no sound (videos are muted).
- The frame is split into **two stacked halves** (1080×960 each), top and bottom, in the order
  the user names them. Each fills its half (cover; edges cropped). No gaps or black areas.
  (Three thirds is possible with `-p 3` only if the user asks.)
- Both start **blurred together** and become the sharp original **within 3 s** (gentle
  ease-in-out). **No zoom in or out**: the framing never moves; the blur uses an edge-duplicating
  SVG filter so panel edges stay solid. Then they stay sharp until 5 s. Videos play meanwhile.

**Caption (only if the user gives one, e.g. "Cassis")**
- Exactly the 릴스1 caption: Cormorant Garamond Italic 400, white, 133 px, level line with the
  letters leaning an extra 10°, 75% opacity, centred one third down the frame, fades in
  0.4–2.4 s, shown only during part 1.

**Part 2: other photos**
- Every other attached photo, **0.7 s each**, hard cuts, each filling 1080×1920 (cover crop).
- **Mix the order** (unless the user gives one): the user dislikes similar photos back to back.
  Alternate sky-heavy, little-sky (markets, shop fronts, close-ups) and in-between shots, and keep
  the same subject (harbour, market, castle, square, the same street) at least 3–4 photos apart.
  Leave out any photo the user says to drop.

**Quality (the user cares a lot)**
- Part 1 is rendered to lossless PNG frames, photos are resized from the originals with Lanczos,
  and there is exactly **one** encode at the end: H.264 CRF 10, slow preset, accurate RGB→BT.709
  conversion with colour tags. Never add extra compression steps or re-encode a finished file;
  if something must change, re-run the script from the originals.

## Which photo is which

- The user usually names the first-frame photos by position in their message
  (e.g. "첫 프레임은 1, 2번째 사진" = 1st on top, 2nd at the bottom). If they don't, ask that one question.
- Photos sent across several messages for the same reel all go into part 2.

## How to make it

1. Find the attachments' paths (uploads are under `/root/.claude/uploads/...`, listed in order).
2. Decide the part-2 order (mixed as above). Run from the repo:
   ```bash
   my-video/scripts/reels2.sh [-c "Cassis"] <top> <bottom> <part-2 photos in your mixed order ...>
   ```
   Defaults are the agreed ones (2 panels, 5 s, 0.7 s). Options for one-off changes:
   `-p 3` three panels, `-d SECONDS` part-1 length, `-s SECONDS` per photo, `-o OUT.mp4`.
   In cloud sessions it uses the preinstalled headless Chromium.
3. Check: frame count = 150 + 21 × (number of part-2 photos); make a contact sheet of one frame
   per photo and confirm the order and that no similar shots sit together.
4. Send the mp4 (SendUserFile, display "attach"). Reply in Korean, short and plain. List the
   part-2 order in plain words so the user can ask to move a photo by its number.

One-off changes apply to that video only unless the user says they should become the new 릴스2;
then update `my-video/src/Reels2.tsx`, `my-video/scripts/reels2.sh` and this file.
