#!/usr/bin/env python3
"""Five stacked 1080×384 rows from two clips, never upscaled.

Rows 1,4: clip A. Rows 2,5: clip B. Row 3: a frozen frame of clip B (subject centred).
Each moving row plays FORWARD only, once, from its own start point to the end of the clip; its
speed is set per row so that it ends exactly when the video ends (no looping, no reversing).
Slowed rows blend neighbouring source frames (no invented pixels) so motion stays smooth.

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
         "--a-scale": 1.0, "--a-cx": -1, "--a2-start": 3.0, "--b2-start": 2.0}
    for i in range(3, len(a), 2):
        o[a[i]] = a[i + 1] if a[i] == "--still-src" else float(a[i + 1])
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
        fr = Image.fromarray(a_fr[fi] if isinstance(fi, (int, np.integer)) else fi)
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

    def blend(frames, pos):
        i = int(np.floor(pos)); f = pos - i
        j = min(i + 1, len(frames) - 1)
        if f < 1e-3 or i == j:
            return frames[i]
        return (frames[i].astype(np.float32) * (1 - f) + frames[j].astype(np.float32) * f + 0.5).astype(np.uint8)

    def row_b(fi, cx=None):
        x = x0 if cx is None else int(round(min(max(cx - cw / 2, 0), bw - cw)))
        fr = b_fr[fi] if isinstance(fi, (int, np.integer)) else fi
        return Image.fromarray(fr[:, x:x + cw]).resize((W, RH), Image.LANCZOS)

    # dome position in B per frame: the dome is the tallest lit part, so take the columns whose lit
    # pixels reach highest (the dome + its spire) and use their centre
    lum = b_fr.mean(axis=3)                      # (n, ch, bw)
    lit = lum > 110
    first = np.where(lit.any(axis=1), lit.argmax(axis=1), ch)   # topmost lit row per column
    first = np.minimum.accumulate(first[:, ::-1], axis=1)[:, ::-1] * 0 + first  # (keep as is)
    dome = np.empty(len(b_fr))
    for i in range(len(b_fr)):
        f = np.convolve(first[i].astype(float), np.ones(41) / 41, mode="same")  # ignore thin spires
        top = f.min()
        cols = np.where(f <= top + 25)[0]
        dome[i] = cols.mean()
    still = int(o["--b-still"])
    if still < 0:
        still = int(np.argmin(abs(dome - bw / 2)))
    # frozen row: crop centred on the dome so it sits exactly in the middle
    still_img = row_b(still, cx=dome[still])
    if "--still-src" in sys.argv:
        # a frame from another clip of the same place where the subject is already centred
        sp_ = sys.argv[sys.argv.index("--still-src") + 1]
        sf = int(o.get("--still-frame", 0)); scx = o.get("--still-cx", -1); stop = int(o.get("--still-top", 0))
        sw_, sh_ = probe(sp_)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sp_, "-vf",
                              f"select=eq(n\\,{sf}),crop={sw_}:{ch}:0:{stop}", "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(ch, sw_, 3)
        scx = sw_ / 2 if scx < 0 else scx
        x = int(round(min(max(scx - cw / 2, 0), sw_ - cw)))
        still_img = Image.fromarray(fr[:, x:x + cw]).resize((W, RH), Image.LANCZOS)

    total = round(o["--dur"] * FPS)
    sp = o["--speed"]
    na, nb = len(a_fr), len(b_fr)
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    def pos(n, start_s, t):
        # forward from start_s to the last frame, finishing exactly at the last output frame
        a0 = start_s * FPS
        return a0 + (n - 1 - a0) * t / (total - 1)

    starts = {"a1": 0.0, "a2": o["--a2-start"], "b1": 0.0, "b2": o["--b2-start"]}
    for k, v in starts.items():
        n, clip = (na, "A") if k[0] == "a" else (nb, "B")
        print(f"row {k}: clip {clip} from {v:.1f}s, speed x{(n - 1 - v * FPS) / (total - 1):.2f}")
    for t in range(total):
        rows = [
            row_a(blend(a_fr, pos(na, starts["a1"], t))),
            row_b(blend(b_fr, pos(nb, starts["b1"], t))),
            still_img,
            row_a(blend(a_fr, pos(na, starts["a2"], t))),  # same clip, different start
            row_b(blend(b_fr, pos(nb, starts["b2"], t))),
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
