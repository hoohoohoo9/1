#!/usr/bin/env python3
"""Five stacked rows (1080×384 each) cut from ONE video, each kept on a tracked subject (the dome).

Scene 1: subject centred in every row. Rows 1,5 forward, 2,4 reversed, 3 frozen.
Scene 2: subject on a diagonal (row 1 right … row 5 left). Rows 1,2 forward, 4,5 reversed, 3 frozen.

Usage: five_rows.py SRC.mp4 OUT.mp4 [--scene SECONDS] [--scale S] [--top Y] [--offset PX]
  --scale  output px per source px (<=1, so nothing is upscaled; default 0.65)
  --top    first source row of the crop (default 610)
  --offset diagonal step in output px between rows in scene 2 (default 130)
Crops come straight from the decoded source frames (Lanczos down-scale), one final H.264 CRF 10 encode.
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

W, RH, FPS = 1080, 384, 30


def track(src, sw, sh):
    """Dome x (source px) per frame: brightness centroid of the band just above the roofline."""
    w, h = 540, round(sh * 540 / sw)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    y0, y1 = round(600 / sh * h), round(800 / sh * h)
    band = np.clip(fr[:, y0:y1, :] - 80, 0, None)
    xs = (band.sum(1) * np.arange(w)).sum(1) / np.maximum(band.sum(1).sum(1), 1) * (sw / w)
    k = np.ones(9) / 9  # light smoothing so the crop never jitters
    pad = np.pad(xs, 4, mode="edge")
    return np.convolve(pad, k, mode="valid")


def main():
    a = sys.argv[1:]
    src, out = a[0], a[1]
    opt = {"--scene": 7.5, "--scale": 0.8, "--top": 570.0, "--offset": 130.0}
    i = 2
    while i < len(a):
        opt[a[i]] = float(a[i + 1]); i += 2
    sw, sh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height", "-of", "csv=p=0", src], capture_output=True,
                                     text=True).stdout.strip().split(","))
    s = opt["--scale"]
    cw, ch = round(W / s), round(RH / s / 2) * 2  # even height (yuv420 crop)
    top = int(opt["--top"])
    dome = track(src, sw, sh)

    # decode only the needed band of every frame, full resolution
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", f"crop={sw}:{ch}:0:{top}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, ch, sw, 3)
    n = len(frames)
    dome = dome[:n]
    per = round(opt["--scene"] * FPS)
    assert per <= n, f"scene needs {per} frames, video has {n}"
    # Fixed crops (the camera's own drift is the movement). Centre them on where the dome is halfway
    # through the clip, so it crosses the middle of every row; that moment is the frozen frame.
    C = float(np.median(dome[:per]))
    still = int(np.argmin(abs(dome[:per] - C)))

    def panel(fi, off_px):
        # off_px: where the dome sits (output px from the row centre) at the frozen moment
        cx = C - off_px / s
        x0 = int(round(min(max(cx - cw / 2, 0), sw - cw)))
        im = Image.fromarray(frames[fi][:, x0:x0 + cw])
        return im.resize((W, RH), Image.LANCZOS)

    o = opt["--offset"]
    scenes = [
        # (frame index function, dome offset) per row
        [(lambda t: t, 0), (lambda t: per - 1 - t, 0), (lambda t: still, 0), (lambda t: per - 1 - t, 0), (lambda t: t, 0)],
        [(lambda t: t, 2 * o), (lambda t: t, o), (lambda t: still, 0), (lambda t: per - 1 - t, -o), (lambda t: per - 1 - t, -2 * o)],
    ]
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    k = 0
    for rows in scenes:
        for t in range(per):
            canvas = Image.new("RGB", (W, RH * 5))
            for r, (fn, off) in enumerate(rows):
                canvas.paste(panel(fn(t), off), (0, r * RH))
            canvas.save(f"{tmp}/{k:05d}.png", compress_level=1)
            k += 1
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "10", "-preset", "slow", "-tune", "film",
        "-x264-params", "keyint=60:aq-mode=3", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out],
        check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(f"Done: {out} ({k / FPS:.1f}s), still frame {still}, crop {cw}x{ch} → {W}x{RH} (scale {s})")


if __name__ == "__main__":
    main()
