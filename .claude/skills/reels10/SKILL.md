---
name: reels10
description: "\"릴스10\" — make an Instagram Reel (1080×1920 mp4, plus a 4K copy) in two halves: the user's fixed FUJIFILM GFX100RF camera picture with each photo on its LCD for 1 s, then each photo whole and unedited for 1 s over a blurred copy of itself. Use whenever the user says \"릴스10\", \"릴스10으로 만들어줘\" or similar with photos attached."
---

# 릴스10

1. **LCD part**: the "첫장" picture (skill `firstpage`) stays still; only the photo on the LCD changes,
   1 s each, hard cuts. LCD contrast/saturation is exactly the `firstpage` look.
2. **Original part**: the same photos in the same order, 1 s each, whole, **no colour change, no crop**.
   The empty space is the same photo enlarged, strongly blurred and slightly darker. **Never white**
   (the user dislikes it).

Length = 2 s × number of photos (9 photos: 18 s). No sound, no text beyond the camera picture's own.

## How

1. Use the photos in the order sent. If the count differs from what the user said, use them all and say so.
2. `pip install opencv-python-headless numpy pillow` if missing; ffmpeg is needed.
3. The camera photo is not in this public repository. If `../firstpage/clean.png` is missing, ask the user
   for the camera photo and follow step 1 of `firstpage/SKILL.md`. Never commit it.
4. `python3 .claude/skills/reels10/reels10.py OUT PHOTO1 PHOTO2 ...` (about 100 s for 10 photos; `--no-4k`
   skips the 4K copy). It prints the pixel error against the source; about 1 to 2 of 255 is normal.
5. Look at `OUT_sheet.png` before sending. Tell the user if a photo is too dark to read on the small LCD.
6. Send `OUT.mp4` (for upload) and `OUT_4K.mp4` (archive), with the English captions from `CLAUDE.md`.

Quality matters most to the user: ask for original files, and say that phone apps may shrink photos on upload.
