---
name: reels4
description: "릴스4" — make an Instagram Reel (1080×1920 mp4) in a "viewfinder" style: each photo is shown whole on white with a white camera frame (border + 3×3 grid) around its subject, then a quick sideways push reveals that framed part full screen, then on to the next photo. Use whenever the user says "릴스4", "릴스4로 만들어줘" or similar with photos attached.
---

# 릴스4

The user's own name for this recipe, made from an Instagram reel they screen-recorded
(2026-12-02). They attach photos and say "릴스4로 만들어줘". Draft status: the first demo was
sent; follow any changes the user asks for and keep this file up to date.

## What it looks like

For each photo, two views of 1 s each, joined by 0.3 s pushes (the old view slides out left,
the new one slides in from the right, quick ease-in-out):
1. **Whole photo** fitted inside 1080×1920 on a **white** background (white bands above/below a
   landscape photo). Over it, a **9:16 white frame** (4 px border, rule-of-thirds lines at 75%
   white) around the subject, like a camera crop guide.
2. **Close-up**: exactly the framed part, full screen.
Then push to the next photo's whole view. No sound, no text unless asked.

Choosing the frame: look at each photo and put the frame on its subject (a building, a bridge
tower, a person). Bigger is safer for quality: keep the frame at least 1080 px wide in the
original photo's pixels (the script warns when the close-up would be enlarged).

## How to make it

```bash
my-video/scripts/reels4.sh "<photo>@CX,CY,H" "<photo>@CX,CY,H" ...
```
- `CX,CY` = frame centre as fractions of the upright photo (0–1); `H` = frame height as a fraction
  of the photo height (frame is 9:16). E.g. `@0.27,0.48,0.45`.
- Options: `-t` seconds per view (1), `-p` seconds per push (0.3), `-b` background (#ffffff), `-o` output.
- Quality: photos are EXIF-rotated, both views are pre-rendered at exact size with Lanczos from the
  originals (no browser scaling), frames rendered as PNG, one final H.264 CRF 10 BT.709 encode.

Check: duration = photos × 2 × hold + (photos × 2 − 1) × push; a contact sheet of the whole views
(frame on the subject) and the close-ups. Send the mp4 (SendUserFile, attach); reply in Korean,
short and plain.
