"""Strict check: the page's per-part pixel counts against ray casting where the later part wins a tie (the game's rule)."""

import json, sys
import numpy as np

sys.path.insert(0, ".")
sys.argv = ["x", "items.json", "/dev/null"]
import reference  # each module's top level runs once, on the arguments set before its import

nearest, e1, e2, N = reference.nearest, reference.e1, reference.e2, reference.N
sys.argv = ["x", "/dev/null"]
import build3d

items = build3d.items
g = json.load(open("gpu_counts2.json"))
worst = []
gone_ok = 0
gone_n = 0
for it in items:
    P = it["prims"]
    mins = np.min([p["min"] if p["t"] == "box" else [p["c"][0] - p["r"], p["c"][1] - p["r"], p["z"][0]] for p in P], 0)
    maxs = np.max([p["max"] if p["t"] == "box" else [p["c"][0] + p["r"], p["c"][1] + p["r"], p["z"][1]] for p in P], 0)
    ctr = (mins + maxs) / 2
    r = max(np.linalg.norm(maxs - mins) / 2, 0.02) * 1.08
    gg = (np.arange(N) + 0.5) / N * 2 * r - r
    A, B = np.meshgrid(gg, gg)
    base = ctr + A[..., None] * e1 + B[..., None] * e2
    d = np.stack([nearest(p, base) for p in P])
    top = d.max(0)
    vis = np.isfinite(top)
    with np.errstate(invalid="ignore"):
        tied = (np.abs(d - top) <= 1e-6 * max(r, 1)) & vis
    winner = np.where(vis, len(P) - 1 - np.argmax(tied[::-1], 0), -1)  # the last tied part
    ref = np.array([(winner == j).sum() for j in range(len(P))])
    gpu = np.array(g[it["id"]])
    tot = vis.sum()
    worst.append((np.abs(gpu - ref).max() / tot, it["id"], int(np.argmax(np.abs(gpu - ref))), P))
    for a, _ in it["gone"]:
        gone_n += 1
        gone_ok += gpu[a - 1] == 0
worst.sort(key=lambda t: -t[0])
print(
    f"items {len(worst)}; largest per-part miss {100 * worst[0][0]:.2f}% of the object's pixels;",
    f">1%: {sum(w[0] > 0.01 for w in worst)}, >0.5%: {sum(w[0] > 0.005 for w in worst)}",
)
for w in worst[:6]:
    p = w[3][w[2]]
    print(f"  {w[1]} part {w[2] + 1} {p['t']} {'r=%.3f' % p['r'] if p['t'] == 'cyl' else ''} miss {100 * w[0]:.2f}%")
print(f"parts wholly inside a later part: {gone_n}; drawn with zero pixels: {gone_ok}")
