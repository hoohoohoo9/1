---
name: firstpage
description: "첫장" — make the user's fixed Instagram first slide (3060×4080 jpg): their FUJIFILM GFX100RF camera photo seen from above, with the photo they send shown on the camera's LCD. Use whenever the user says "첫장", "첫장 만들어줘", "첫 장면 만들어줘" or similar with a photo attached.
---

# 첫장

The user sends one or more photos and says "첫장 만들어줘". Make one first slide per photo. A still
image, not a reel.

## The look (agreed step by step, don't change unprompted)

- Background: the user's own camera photo, untouched apart from the LCD and the redrawn text.
- Text: FUJIFILM / GFX100RF, Courier 10 Pitch, centred. **No place name** (on hold; `--place` adds
  it as a third line, 15% smaller, only when the user asks).
- The red **RF** of GFX100RF on the camera body is redrawn brighter and redder at 60% strength (nearly black in the photo; full strength was too much).
- The lens hood is on the vertical centre line.
- Portrait photos are turned 90° clockwise on the LCD; landscape photos are not turned.
- The photo stays inside the LCD: straight top edge just below the dial, only the eyecup overlaps a corner.
- **It must look like a lit LCD behind glass**, not a pasted print; the user keeps coming back to this.
  Contrast -3.75, saturation x0.92 (the user halved the earlier -15 / x0.68 twice: stay close to the original), panel a bit brighter than the room, thin shade along the picture's
  rim, one broad soft veil of reflected light. **Keep it subtle**: crisp diagonal streaks were tried
  and rejected as overdone. `--ref 0.6` = weaker, `--ref 1.5` = stronger.
- **Nothing written on the LCD**: no ISO, shutter, battery, focus frame. The user tried it and had it
  all removed. (`--ui` still draws it, only if they ask.)
- The black border keeps its photographed black: no glow or blur from the picture on it (that read as
  the photo running over the border). Only a very faint reflection may cross it.

## How

1. The camera photo is **not in this repository** (the repository is public). If `clean.png` is missing
   next to the script, ask the user to attach the camera photo (original 3060×4080 with the printed text)
   and pass it once with `--camera FILE`. Never commit the photo or `clean.png` unless the user agrees.
2. Needs `pip install opencv-python-headless numpy pillow`.
3. `python3 .claude/skills/firstpage/firstpage.py PHOTO OUT.jpg [--camera FILE] [--focus X Y]`
   The LCD is about 1.57:1, so photos are cropped a little; look at the photo and use `--focus`
   (0..1, before turning) to keep the subject.
4. Look at the result, zoomed in on the LCD. Very dark or very bright photos may need a small adjustment.
5. Send the jpg (SendUserFile) and reply in Korean, short and plain.
