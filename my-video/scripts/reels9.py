#!/usr/bin/env python3
"""릴스9: rounded panels on a plain background, regrouping over time.

Timeline (seconds):
  0-2   all five rows (5 stacked rounded panels)
  2-4   items 1+2 (2 stacked panels)
  4-6   item 3 alone (one big panel)
  6-8   items 4+5 (2 stacked panels)
  8-    items 1..5 one by one, --each seconds each (one big panel)
An item is a photo or a video. Each item has a focus point (cy, fraction of its height; cx optional)
that every panel crop is centred on, so the chosen part stays in view at every panel size.
Video items run on their own clock, advancing only while they are on screen, at normal speed.

Panels: margin 26, gap 18, corner radius 40 (anti-aliased), background --bg.
Pixels are cropped from the originals and resized once with Lanczos; one final H.264 encode
(CRF 8, BT.709). Items smaller than a panel have to be enlarged; the script reports it.

Usage: reels9.py OUT.mp4 [--bg black|blur] [--each 1.75] [--group 2] [--singles 1,2,3,4,5]
                 item@cy[,cx][;cy5] x5
  ;cy5 = a different focus for the 5-row first scene only.
  --bg blur: the background is the same layout without gaps, blurred and slightly dimmed, so each
  panel sits on a soft continuation of its own picture.
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

W, H, FPS = 1080, 1920, 30
M, G, R = 24, 16, 40
if "--tight" in sys.argv:  # panels edge to edge, no margins or gaps (corners stay rounded)
    sys.argv.remove("--tight"); M, G = 0, 0
VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv")


def panels(n):
    h = (H - 2 * M - (n - 1) * G) / n
    return [(M, round(M + i * (h + G)), W - 2 * M, round(h)) for i in range(n)]


def rounded_mask(w, h, r=R, ss=4):
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def cover_box(iw, ih, pw, ph, cx, cy):
    """Largest crop of aspect pw:ph inside iw×ih, centred on (cx, cy) as fractions, clamped."""
    if iw / ih > pw / ph:
        ch = ih; cw = ih * pw / ph
    else:
        cw = iw; ch = iw * ph / pw
    x = min(max(cx * iw - cw / 2, 0), iw - cw)
    y = min(max(cy * ih - ch / 2, 0), ih - ch)
    return (x, y, x + cw, y + ch)


class Item:
    def __init__(self, spec):
        path, f = spec.rsplit("@", 1)
        f, _, f5 = f.partition(";")
        p = [float(v) for v in f.split(",")]
        self.cy = p[0]; self.cx = p[1] if len(p) > 1 else 0.5
        self.cy5 = float(f5) if f5 else None
        self.video = path.lower().endswith(VIDEO_EXT)
        self.shown = 0  # frames already shown (video clock)
        if self.video:
            info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=r_frame_rate", "-of", "csv=p=0", path],
                                  capture_output=True, text=True).stdout.strip()
            a, b = info.split(",")[0].split("/"); self.fps = float(a) / float(b)
            # ffmpeg applies the phone's rotation flag, so frames come out upright
            probe = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-frames:v", "1",
                                    "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            import io
            im0 = Image.open(io.BytesIO(probe)); self.w, self.h = im0.size
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            self.frames = np.frombuffer(raw, np.uint8).reshape(-1, self.h, self.w, 3)
        else:
            self.img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
            self.w, self.h = self.img.size
        self.warned = set()

    def frame(self):
        if not self.video:
            return self.img
        i = min(int(self.shown / FPS * self.fps), len(self.frames) - 1)
        return Image.fromarray(self.frames[i])

    def render(self, pw, ph, five=False):
        cy = self.cy5 if (five and self.cy5 is not None) else self.cy
        box = cover_box(self.w, self.h, pw, ph, self.cx, cy)
        scale = pw / (box[2] - box[0])
        if scale > 1.001 and (pw, ph) not in self.warned:
            self.warned.add((pw, ph))
            print(f"  note: enlarging {'video' if self.video else 'photo'} x{scale:.2f} for a {pw}x{ph} panel")
        return self.frame().resize((pw, ph), Image.LANCZOS, box=box)


def main():
    a = sys.argv[1:]
    out = a.pop(0)
    opt = {"--bg": "black", "--each": 1.75, "--group": 2.0, "--singles": "1,2,3,4,5"}
    while a and a[0] in opt:
        opt[a[0]] = a[1] if a[0] in ("--bg", "--singles") else float(a[1]); a = a[2:]
    items = [Item(s) for s in a]
    assert len(items) == 5, "need 5 items"
    g, e = opt["--group"], opt["--each"]
    singles = [int(v) - 1 for v in opt["--singles"].split(",")]
    plan = [(g, [0, 1, 2, 3, 4]), (g, [0, 1]), (g, [2]), (g, [3, 4])] + [(e, [i]) for i in singles]
    masks = {}
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    k, t0 = 0, 0.0
    for dur, idx in plan:
        end = round((t0 + dur) * FPS)
        boxes = panels(len(idx))
        while k < end:
            five = len(idx) == 5
            tiles = [items[i].render(pw, ph, five) for (x, y, pw, ph), i in zip(boxes, idx)]
            if opt["--bg"] == "blur":
                # same pictures stretched over the whole screen (no gaps), blurred and dimmed
                bg = Image.new("RGB", (W, H))
                n = len(idx); hh = H / n
                for r, i in enumerate(idx):
                    y0, y1 = round(r * hh), round((r + 1) * hh)
                    bg.paste(items[i].render(W, y1 - y0, five), (0, y0))
                small = bg.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
                canvas = small.resize((W, H), Image.BICUBIC).point(lambda v: int(v * 0.85))
            else:
                canvas = Image.new("RGB", (W, H), opt["--bg"])
            for (x, y, pw, ph), tile in zip(boxes, tiles):
                if (pw, ph) not in masks:
                    masks[(pw, ph)] = rounded_mask(pw, ph)
                canvas.paste(tile, (x, y), masks[(pw, ph)])
            for i in idx:
                items[i].shown += 1
            canvas.save(f"{tmp}/{k:05d}.png", compress_level=1)
            k += 1
        t0 += dur
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "8", "-preset", "slow", "-tune", "film",
        "-x264-params", "keyint=60:aq-mode=3", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out],
        check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(f"Done: {out} ({k / FPS:.2f}s)")


if __name__ == "__main__":
    main()
