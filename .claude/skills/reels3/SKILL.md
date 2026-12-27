---
name: reels3
description: "릴스3" — make an Instagram Reel (1080×1920 mp4) from the user's videos and photos: two clips (videos, or a photo and a video) stacked as top/bottom halves for 4 s with an optional city name between them, then the other videos (2.5 s each) and photos (1 s each) follow in a mixed order. No effects, no sound, maximum quality. Use whenever the user says "릴스3", "릴스3로 만들어줘" or similar with videos/photos attached.
---

# 릴스3

The user's own name for this recipe (saved 2026-12-02 from the Budapest reel, final version
`budapest-reel-10`; see "Reference build" below). They attach
videos and photos and say "릴스3로 만들어줘". Make the video and send it back.

## What it looks like (agreed with the user, don't change unprompted)

**First scene (4 s)**
- 1080×1920, 30 fps. Two clips play at the same time, stacked as **top and bottom halves**
  (1080×960 each). Usually two videos; a photo can take one half (the user replaced a half with a
  photo). A video is scaled to fill 1080×1920 (cover) and then a 960 px-high band is cut out of it.
  No blur, no zoom animation, no transitions.
- **Keep each half's main subject in the centre of its half** (the user asked for the parliament
  to be centred). Check with centre lines drawn on a still before rendering.
- Pick the band so the main subject is in it. Look at frames first (scale to 1080×1920 with a
  240 px grid) and set the offset: e.g. the tram video needed `@900` so the tram is the star;
  the far-away parliament needed `@360`. Default `@480` = centre.
- **Zooming a half** (e.g. "확대해서 물결이랑 국회의사당 같이"): use `@crop=W:H:X:Y` on the ORIGINAL
  video's pixels (4K phone clips are 2160×3840). Keep W ≥ 1080 so it is never upscaled (2× is the
  most zoom with no quality loss) and W:H ≈ 9:8. Try crops on a still frame first.
  Budapest example: far parliament, centred with ripples below `@crop=1350:1200:485:1060`.
- A photo in a half is fitted straight into 1080×960 (keeps more of a landscape photo).
- Which two videos: the ones the user names (e.g. "1, 2번째 보낸 영상" = by the order they sent
  them). If unclear, ask that one question.

**Caption (only if the user gives one, e.g. a city name "Budapest")**
- Same look as 릴스1 (Cormorant Garamond Italic 400, white, letters leaning an extra 10°, 75%
  opacity) but **no effect: fully visible from the very first frame**, shown only during the first
  scene (every one of its frames). Agreed for 릴스3: **93 px**
  (70% of 릴스1's 133) and centred **between the two halves (y = 960)**.
- If the user asks to see it first ("우선 사진으로"), capture a first-scene
  frame to `my-video/public/preview/first.png` and render
  `npx remotion still CaptionPreview out/x.png --frame=90 --props='{"image":"preview/first.png","text":"…","top":960,"size":93}'`.
- In the video: `-c "Budapest"` (with `-y` centre px and `-z` size px for one-off changes). The text
  is rendered as a transparent layer and blended onto the footage inside the single final encode.

**After that**
- Every other video plays **2.5 s** (from its start), every photo shows **1 s**; hard cuts; each
  fills 1080×1920 (cover crop, edges cut — say so if a landscape clip loses a lot).
- **Mix the order** unless the user gives one: similar shots must not sit together (e.g. gold
  night parliament, silhouettes at dusk, bridges, trams, window views). Spread the videos out.
  End on a strong shot.
- If the user later moves, swaps, or deletes items, do exactly that, even if it puts similar shots
  together; just mention it once.
- No sound (the user adds music in Instagram). No text unless asked.

**Duplicates**
- If two uploads are the same footage (e.g. `x.MOV` and a trimmed `x_1.mp4`), use one and say so.

**Quality (the user said: absolutely no quality loss)**
- Photos: EXIF-rotated and Lanczos-resized from the originals to lossless PNG. Videos: cut from
  the originals. One single encode at the end: H.264 CRF 10, slow preset, accurate BT.709
  conversion with colour tags. Never re-encode a finished file; for any change, rebuild from the
  originals with the script.
- After building, measure: frame count must equal 120 + 75 × videos + 30 × photos; spot-check
  quality with PSNR against the source (videos came out ~53 dB, photos ~42 dB).

## How to make it

1. Inspect the uploads (`/root/.claude/uploads/...`): `ffprobe` each video (size, fps, length)
   and grab a frame or two to see what is in it.
2. Run from the repo:
   ```bash
   my-video/scripts/reels3.sh [-c "Budapest"] "<top>[@Y]" "<bottom>[@Y]" <item> <item> ...
   ```
   Items are videos or photos in the final order. Options for one-off changes:
   `-d` first-scene seconds (4), `-v` seconds per video (2.5), `-s` seconds per photo (1), `-o` output.
3. Check: frame count, and a contact sheet with one frame per segment (order, crops, no black).
4. Send the mp4 (SendUserFile, display "attach"). Reply in Korean, short and plain; list the order
   in words (mark videos with 🎬) so the user can point at items by time or position.

## Reference build (Budapest, approved)

```bash
U=/root/.claude/uploads/<session>
my-video/scripts/reels3.sh -c Budapest \
  "$U/<front parliament photo>.webp" \
  "$U/<far parliament video>.mp4@crop=1350:1200:485:1060" \
  <tram video> <photos and videos in the agreed order ...>
```
Top half: photo (fitted to 1080×960). Bottom half: 4K video zoomed 1.6× from the original pixels,
parliament centred. "Budapest" 93 px, static, centred between the halves. Then the tram video,
then photos at 1 s and videos at 2.5 s.

One-off changes apply to that video only unless the user says they should become the new 릴스3;
then update `my-video/scripts/reels3.sh` and this file.
