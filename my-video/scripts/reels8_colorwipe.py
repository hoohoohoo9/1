#!/usr/bin/env python3
"""릴스8 (draft): 3×3 grid of 9 photos fills the 1080×1920 screen, starts black & white, and colour
sweeps down from the top edge to the bottom with a soft edge. Then it holds in colour.

Usage: reels8_colorwipe.py OUT.mp4 [--wipe S] [--start S] [--hold S] p1 ... p9  (row by row)
Photos are EXIF-rotated, cover-cropped to 360×640 with Lanczos, compositing is per-pixel in
float, one final H.264 CRF 10 BT.709 encode.
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageOps

W, H, FPS = 1080, 1920, 30
CW, CH = W // 3, H // 3


def tile(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return ImageOps.fit(im, (CW, CH), Image.LANCZOS)


def main():
    args = sys.argv[1:]
    out = args.pop(0)
    opt = {"--wipe": 2.0, "--start": 0.5, "--hold": 1.5}
    while args and args[0] in opt:
        opt[args[0]] = float(args[1]); args = args[2:]
    assert len(args) == 9, "need 9 photos"
    grid = Image.new("RGB", (W, H))
    for i, p in enumerate(args):
        grid.paste(tile(p), ((i % 3) * CW, (i // 3) * CH))
    col = np.asarray(grid, dtype=np.float32)
    lum = col @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    bw = np.repeat(lum[:, :, None], 3, axis=2)

    soft = 160.0  # px of soft edge
    y = np.arange(H, dtype=np.float32)[:, None, None]
    start, wipe, hold = (round(opt[k] * FPS) for k in ("--start", "--wipe", "--hold"))
    total = start + wipe + hold
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    for f in range(total):
        u = min(1.0, max(0.0, (f - start) / wipe))
        u = u * u * (3 - 2 * u)  # ease in-out
        edge = -soft + u * (H + 2 * soft)  # colour line moves from above the top to below the bottom
        m = np.clip((edge - y) / soft + 0.5, 0, 1)  # 1 above the line (colour), 0 below (b&w)
        frame = bw + (col - bw) * m
        Image.fromarray(np.clip(frame + 0.5, 0, 255).astype(np.uint8)).save(f"{tmp}/{f:05d}.png", compress_level=1)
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
