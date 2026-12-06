#!/usr/bin/env python3
"""Five stacked 1080×384 rows from two clips, never upscaled.

Rows 1,4: clip A. Rows 2,5: clip B. Row 3: a frozen frame of clip B (subject centred).
Each moving row plays its clip back and forth (boomerang) so it never jumps, and the two rows
that share a clip start at different points (half a cycle apart).

A clip narrower than 1080 at 1:1 is shown at its real pixel size in the middle of the row and the
sides are filled with a blurred, darkened copy of the same frame (no stretching of real detail).
Wider clips are only ever scaled DOWN (Lanczos). One final H.264 encode (CRF 8, BT.709).

Usage: rows_mix.py A.mp4 B.mp4 OUT.mp4 [--dur 15] [--speed 1]
       [--a-top 120] [--b-top 290] [--b-scale 0.56] [--b-still auto]
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageFilter

W, RH, FPS = 1080, 384, 30


def probe(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    return map(int, out.strip().split(","))


def decode(src, crop):
    w, h = crop[0], crop[1]
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", "crop=%d:%d:%d:%d" % crop,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def boomerang(n, t, speed, phase):
    """Source frame for output frame t: forward then backward, never a jump."""
    period = 2 * (n - 1)
    p = int(round(t * speed + phase * period)) % period
    return p if p < n else period - p


def main():
    a = sys.argv[1:]
    A, B, out = a[:3]
    o = {"--dur": 15.0, "--speed": 1.0, "--a-top": 120, "--b-top": 290, "--b-scale": 0.56, "--b-still": -1,
         "--a-scale": 1.0, "--a-cx": -1}
    for i in range(3, len(a), 2):
        o[a[i]] = float(a[i + 1])
    aw, ah = probe(A)
    bw, bh = probe(B)

    # clip A: a band that becomes 384 high at --a-scale (1 = real pixels; >1 enlarges, the user's choice)
    sa = o["--a-scale"]
    a_ch = round(RH / sa)
    a_fr = decode(A, (aw, a_ch, 0, int(o["--a-top"])))
    # clip B: a band that becomes 384 high after scaling down
    s = o["--b-scale"]
    assert s <= 1, "never upscale"
    cw, ch = min(bw, round(W / s)), round(RH / s / 2) * 2
    b_fr = decode(B, (bw, ch, 0, int(o["--b-top"])))
    x0 = (bw - cw) // 2

    def row_a(fi):
        fr = Image.fromarray(a_fr[fi])
        if sa != 1.0:
            cw_a = round(W / sa)
            cx = aw / 2 if o["--a-cx"] < 0 else o["--a-cx"]
            x = int(round(min(max(cx - cw_a / 2, 0), aw - cw_a)))
            return fr.crop((x, 0, x + cw_a, a_ch)).resize((W, RH), Image.LANCZOS)
        if aw >= W:
            return fr.crop(((aw - W) // 2, 0, (aw - W) // 2 + W, RH))
        bg = fr.resize((W, round(RH * W / aw)), Image.LANCZOS)
        bg = bg.crop((0, (bg.height - RH) // 2, W, (bg.height - RH) // 2 + RH))
        bg = bg.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.7))
        bg.paste(fr, ((W - aw) // 2, 0))
        return bg

    def row_b(fi):
        return Image.fromarray(b_fr[fi][:, x0:x0 + cw]).resize((W, RH), Image.LANCZOS)

    still = int(o["--b-still"])
    if still < 0:
        # frame where B's bright subject (in the band's top half) is most centred
        tops = b_fr[:, : ch // 2, x0:x0 + cw].mean(axis=3)
        tops = np.clip(tops - 80, 0, None).sum(axis=1)
        cx = (tops * np.arange(cw)).sum(1) / np.maximum(tops.sum(1), 1)
        still = int(np.argmin(abs(cx - cw / 2)))
    still_img = row_b(still)

    total = round(o["--dur"] * FPS)
    sp = o["--speed"]
    na, nb = len(a_fr), len(b_fr)
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    for t in range(total):
        rows = [
            row_a(boomerang(na, t, sp, 0.0)),
            row_b(boomerang(nb, t, sp, 0.0)),
            still_img,
            row_a(boomerang(na, t, sp, 0.5)),  # same clip, different starting point
            row_b(boomerang(nb, t, sp, 0.5)),
        ]
        canvas = Image.new("RGB", (W, RH * 5))
        for r, im in enumerate(rows):
            canvas.paste(im, (0, r * RH))
        canvas.save(f"{tmp}/{t:05d}.png", compress_level=1)
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "8", "-preset", "slow", "-tune", "film",
        "-x264-params", "keyint=60:aq-mode=3", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out],
        check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(f"Done: {out} ({total / FPS:.1f}s) A {aw}x{ah} 1:1, B crop {cw}x{ch} scale {s}, still frame {still}")


if __name__ == "__main__":
    main()
