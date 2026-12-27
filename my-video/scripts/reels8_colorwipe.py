#!/usr/bin/env python3
"""릴스8 (draft): 3×3 grid of 9 photos fills the 1080×1920 screen, starts black & white, and colour
sweeps down from the top edge to the bottom with a soft edge. Then it holds in colour.

Usage: reels8_colorwipe.py OUT.mp4 [--wipe S] [--start S] [--hold S] [--text NAME] p1 ... p9
  (photos row by row). The colour line moves at a constant speed, so each row takes wipe/3 s.
  --text puts a city name on the colour line; it travels down with it (릴스1 caption style:
  Cormorant Garamond Italic, white, letters leaning an extra 10°, 75% opacity).
Photos are EXIF-rotated, cover-cropped to 360×640 with Lanczos, compositing is per-pixel in
float, one final H.264 CRF 10 BT.709 encode.
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 60  # 60 fps: smoother moving line/text (Instagram Reels supports 60)
CW, CH = W // 3, H // 3


def tile(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return ImageOps.fit(im, (CW, CH), Image.LANCZOS)


FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cormorant-garamond-400-italic.ttf")


def caption(text, size=133, opacity=0.75):
    """White italic name with a soft shadow, letters leaning an extra 10°, as an RGBA image."""
    font = ImageFont.truetype(FONT, size)
    l, t, r, b = font.getbbox(text)
    pad = 60
    w, h = r - l + 2 * pad, b - t + 2 * pad
    txt = Image.new("L", (w, h), 0)
    ImageDraw.Draw(txt).text((pad - l, pad - t), text, font=font, fill=255)
    k = 0.176  # tan(10°)
    shear = lambda im: im.transform(im.size, Image.AFFINE, (1, k, -k * h / 2, 0, 1, 0), Image.BICUBIC)
    txt = shear(txt)
    shadow = txt.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.35))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste((0, 0, 0, 255), (0, 0), shadow)
    white = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    white.putalpha(txt.point(lambda v: int(v * opacity)))
    return Image.alpha_composite(out, white)


def main():
    args = sys.argv[1:]
    out = args.pop(0)
    opt = {"--wipe": 5.25, "--start": 0.0, "--hold": 1.0}
    text = ""
    while args and (args[0] in opt or args[0] == "--text"):
        if args[0] == "--text":
            text = args[1]
        else:
            opt[args[0]] = float(args[1])
        args = args[2:]
    assert len(args) == 9, "need 9 photos"
    grid = Image.new("RGB", (W, H))
    for i, p in enumerate(args):
        grid.paste(tile(p), ((i % 3) * CW, (i // 3) * CH))
    col = np.asarray(grid, dtype=np.float32)
    lum = col @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    bw = np.repeat(lum[:, :, None], 3, axis=2)

    soft = 120.0  # px of soft edge
    cap = caption(text) if text else None
    y = np.arange(H, dtype=np.float32)[:, None, None]
    start, wipe, hold = (round(opt[k] * FPS) for k in ("--start", "--wipe", "--hold"))
    total = start + wipe + hold
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    for f in range(total):
        u = min(1.0, max(0.0, (f - start) / wipe))
        edge = u * H  # colour line: top of the screen → bottom, constant speed (one row per wipe/3 s)
        m = np.clip((edge - y) / soft + 0.5, 0, 1)  # 1 above the line (colour), 0 below (b&w)
        frame = bw + (col - bw) * m
        img = Image.fromarray(np.clip(frame + 0.5, 0, 255).astype(np.uint8))
        if cap is not None and f < start + wipe:
            # the name rides on the line (kept fully on screen at the very top/bottom)
            cy = min(max(edge, cap.height / 2), H - cap.height / 2)
            top = cy - cap.height / 2
            iy = int(np.floor(top)); fy = top - iy
            # sub-pixel placement: shift the text by the fractional part so it glides exactly with
            # the colour line instead of stepping by whole pixels
            moved = cap.transform(cap.size, Image.AFFINE, (1, 0, 0, 0, 1, -fy), Image.BICUBIC)
            img.paste(moved, ((W - cap.width) // 2, iy), moved)
        img.save(f"{tmp}/{f:05d}.png", compress_level=1)
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "10", "-preset", "slow", "-tune", "film",
        "-x264-params", "keyint=60", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out], check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(f"Done: {out} ({total / FPS:.1f}s)")


if __name__ == "__main__":
    main()
