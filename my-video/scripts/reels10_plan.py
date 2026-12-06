#!/usr/bin/env python3
"""Plan a 릴스10 order + timing for many photos.
Usage: reels10_plan.py SEED first_id hero1,hero2,hero3 final_id id ...   (ids = upload basenames)
Prints "path:seconds" items for reels10.py. Order is random but greedy-dissimilar (colour + layout),
so similar shots never sit next to each other. Rhythm keeps the reference's proportions."""
import sys, random, numpy as np
from PIL import Image, ImageOps
U = "/root/.claude/uploads/f8c29971-9034-5849-bc5f-d13c98816165"
seed, first, heroes, final, *ids = sys.argv[1:]
heroes = heroes.split(",")
rng = random.Random(int(seed))
def feat(k):
    im = ImageOps.exif_transpose(Image.open(f"{U}/{k}-image.jpg")).convert("RGB")
    im = ImageOps.fit(im, (9, 16), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    return a.ravel()
F = {k: feat(k) for k in set(ids) | set(heroes) | {first, final}}
dist = lambda a, b: np.abs(F[a] - F[b]).mean()
n = len(set(ids) | set(heroes) | {first, final})
# section sizes scaled from the reference (14, 3, 7, 11, 8, 1 of 44)
rest = n - 4
s1 = round(rest * 14 / 40); s3 = round(rest * 7 / 40); s4 = round(rest * 11 / 40); s5 = rest - s1 - s3 - s4
geo = lambda a, b, k: [a * (b / a) ** (i / (k - 1)) for i in range(k)] if k > 1 else [a]
K1 = float(__import__("os").environ.get("R10_K1", "1"))  # stretch for section 1
durs = [d * K1 for d in geo(0.07, 0.35, s1)] + [0.9, 1.2, 0.9] + geo(0.47, 0.13, s3) + [0.1] * s4 + geo(0.13, 0.34, s5) + [0.85]
fixed = {0: first, s1: heroes[0], s1 + 1: heroes[1], s1 + 2: heroes[2], len(durs) - 1: final}
pool = [k for k in dict.fromkeys(ids) if k not in fixed.values()]
order = []
for i in range(len(durs)):
    if i in fixed:
        order.append(fixed[i]); continue
    prev = order[-2:]
    nxt = fixed.get(i + 1)
    score = lambda k: min(dist(k, p) for p in prev) + (dist(k, nxt) if nxt else 0)
    cand = sorted(pool, key=score, reverse=True)[:4]
    pick = rng.choice(cand); pool.remove(pick); order.append(pick)
assert not pool and len(order) == len(durs)
for k, d in zip(order, durs):
    print(f"{U}/{k}-image.jpg:{d:.4f}")
print(f"# {len(order)} photos, {sum(durs):.2f}s, sections {s1},3,{s3},{s4},{s5},1", file=sys.stderr)
