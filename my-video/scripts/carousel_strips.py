#!/usr/bin/env python3
"""Carousel: a cover of N stacked rounded strips on black + each photo alone (rounded) on black.
1080×1350 (4:5). Crops come from the originals; scale factor printed (≤1 means no enlargement).
Usage: carousel_strips.py OUTDIR photo@cx,cy[,w][;scx,scy] ...
  cover crop: centre (cx,cy) in source px, optional crop width w (default = panel width at 1:1,
  limited by the photo); single-slide crop centre (scx,scy) optional (default photo centre).
"""
import os, sys
from PIL import Image, ImageDraw, ImageOps

W, H, M, G, R = 1080, 1350, 24, 16, 44


def mask(w, h, r=R, ss=4):
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def crop(im, pw, ph, cx, cy, cw=None):
    sw, sh = im.size
    if cw is None:
        cw = min(pw, sw)  # 1:1 if possible
    cw = min(cw, sw, sh * pw / ph)
    ch = cw * ph / pw
    x = min(max(cx - cw / 2, 0), sw - cw); y = min(max(cy - ch / 2, 0), sh - ch)
    print(f"   crop {cw:.0f}x{ch:.0f} at ({x:.0f},{y:.0f}) → {pw}x{ph}  scale x{pw / cw:.2f}")
    return im.resize((pw, ph), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def main():
    out, specs = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    items = []
    for s in specs:
        p, g = s.rsplit("@", 1)
        g, _, g2 = g.partition(";")
        a = [float(v) for v in g.split(",")]
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        single = tuple(float(v) for v in g2.split(",")) if g2 else (im.width / 2, im.height / 2)
        items.append((im, a, single))
    n = len(items)
    ph = round((H - 2 * M - (n - 1) * G) / n); pw = W - 2 * M
    cover = Image.new("RGB", (W, H), "black"); mk = mask(pw, ph)
    print("cover")
    for i, (im, a, _) in enumerate(items):
        y = M + i * (ph + G)
        cover.paste(crop(im, pw, ph, a[0], a[1], a[2] if len(a) > 2 else None), (M, y), mk)
    cover.save(f"{out}/1_cover.png")
    sh = H - 2 * M; mk2 = mask(pw, sh)
    for i, (im, a, single) in enumerate(items, 2):
        print(f"slide {i}")
        page = Image.new("RGB", (W, H), "black")
        page.paste(crop(im, pw, sh, single[0], single[1], im.width), (M, M), mk2)
        page.save(f"{out}/{i}_photo.png")


if __name__ == "__main__":
    main()
