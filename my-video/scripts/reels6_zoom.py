#!/usr/bin/env python3
"""릴스6: infinite zoom-out loop.

Each photo holds the previous one inside a 9:16 box; the camera zooms out continuously,
so you keep leaving one photo and finding yourself inside the next. The chain is a cycle,
so the end flows back into the start (seamless loop).

Usage: reels6_zoom.py OUT.mp4 SECONDS_PER_STEP [--hold SECONDS] photo@X,Y,W [photo@X,Y,W ...]
  SECONDS_PER_STEP = zoom time between photos; --hold = pause on each photo while it fills the
  screen (default 0). The zoom eases in and out so it starts and stops gently.
  X,Y,W = box (in 1080x1920 screen coords of that photo, after a 9:16 cover crop) where the
  PREVIOUS photo in the list sits (the first photo's box holds the last one).
Every layer is resampled once per frame straight from the full-resolution photo (Lanczos).
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageOps

W, H, FPS = 1080, 1920, 30


def load(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    sw, sh = im.size
    if sw / sh > 9 / 16:
        cw = round(sh * 9 / 16); x = (sw - cw) // 2
        im = im.crop((x, 0, x + cw, sh))
    else:
        ch = round(sw * 16 / 9); y = (sh - ch) // 2
        im = im.crop((0, y, sw, y + ch))
    return im


def main():
    out, step = sys.argv[1], float(sys.argv[2])
    args = sys.argv[3:]
    hold = 0.0
    if args and args[0] == "--hold":
        hold = float(args[1]); args = args[2:]
    items = []
    for a in args:
        p, g = a.rsplit("@", 1)
        x, y, w = map(float, g.split(","))
        items.append((load(p), (x, y, w, w * 16 / 9)))
    n = len(items)
    per = round(step * FPS)
    held = round(hold * FPS)
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    f = 0
    for k in range(n):
        outer = (k + 1) % n          # this step zooms out from photo k into photo k+1
        rx, ry, rw, _ = items[outer][1]
        Z = W / rw
        Fx, Fy = Z * rx / (Z - 1), Z * ry / (Z - 1)   # fixed point of the zoom
        for i in range(held + per):
            u = max(0, i - held) / per
            t = u * u * (3 - 2 * u)          # smoothstep: gentle start and stop
            s = Z ** (1 - t)
            o = (Fx * (1 - s), Fy * (1 - s))
            frame = Image.new("RGB", (W, H))
            j, sj, oj = outer, s, o
            while sj * W >= 2:
                im, (bx, by, bw, bh) = items[j]
                x0, y0 = oj; x1, y1 = x0 + sj * W, y0 + sj * H
                vx0, vy0, vx1, vy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
                if vx1 > vx0 and vy1 > vy0:
                    ix0, iy0, ix1, iy1 = round(vx0), round(vy0), round(vx1), round(vy1)
                    k_ = im.width / (sj * W)
                    box = (max(0.0, (ix0 - x0) * k_), max(0.0, (iy0 - y0) * k_),
                           min(im.width, (ix1 - x0) * k_), min(im.height, (iy1 - y0) * k_))
                    tile = im.resize((ix1 - ix0, iy1 - iy0), Image.LANCZOS, box=box)
                    frame.paste(tile, (ix0, iy0))
                oj = (oj[0] + sj * bx, oj[1] + sj * by)
                sj = sj * bw / W
                j = (j - 1) % n
            frame.save(f"{tmp}/{f:05d}.png", compress_level=1)
            f += 1
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "10", "-preset", "slow", "-tune", "film",
        "-x264-params", "keyint=60", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out], check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(f"Done: {out} ({f / FPS:.1f}s, {n} photos)")


if __name__ == "__main__":
    main()
