#!/usr/bin/env python3
"""릴스10: speed-ramp photo reel (hard cuts), each photo used once.

Rhythm (from the user's reference): fast start slowing down → 3 slow hero shots → speeding up →
fastest burst → slowing down → one final hero. Section times keep the reference's proportions;
photos are distributed over the sections.

Usage: reels10.py OUT.mp4 photo[@cx[,cy]]:SECONDS ...   (in play order)
Photos: EXIF-rotated, cover-cropped to 1080×1920 around (cx, cy) (default centre), Lanczos.
Cut points are placed on the frame grid from cumulative times (no drift). One H.264 CRF 8 encode.
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageOps

W, H, FPS = 1080, 1920, 30


def load(spec):
    path, _, f = spec.partition("@")
    cx, cy = 0.5, 0.5
    if f:
        p = [float(v) for v in f.split(",")]
        cx = p[0]; cy = p[1] if len(p) > 1 else 0.5
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(cx, cy))


def main():
    out, items = sys.argv[1], sys.argv[2:]
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    t, k, lst = 0.0, 0, []
    for i, it in enumerate(items):
        spec, sec = it.rsplit(":", 1)
        start, end = round(t * FPS), round((t + float(sec)) * FPS)
        t += float(sec)
        p = f"{tmp}/p{i:02d}.png"
        load(spec).save(p)
        lst.append((p, end - start))
        k += end - start
    with open(f"{tmp}/list.txt", "w") as f:
        for p, n in lst:
            f.write(f"file '{p}'\nduration {n / FPS:.6f}\n")
        f.write(f"file '{lst[-1][0]}'\n")
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
        "-vf", f"fps={FPS},scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-frames:v", str(k), "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "8", "-preset", "slow",
        "-tune", "film", "-x264-params", "keyint=60:aq-mode=3", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out],
        check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(f"Done: {out} ({k / FPS:.2f}s, {len(items)} photos)")


if __name__ == "__main__":
    main()
