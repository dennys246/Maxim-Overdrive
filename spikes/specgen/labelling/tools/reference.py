"""Per-part visible pixel counts for the angled view (camera towards (-1,-1,1)), by casting one ray per pixel."""

import json, sys
import numpy as np

items = json.load(open(sys.argv[1]))
N = 300
v = np.array([-1.0, -1.0, 1.0]) / np.sqrt(3)  # towards the camera
e1 = np.cross([0, 0, 1.0], v)
e1 /= np.linalg.norm(e1)  # screen right (camera up is z)
e2 = np.cross(v, e1)  # screen up


def nearest(p, B):
    """Largest s with B + s v inside the part (the surface nearest the camera), else -inf."""
    if p["t"] == "box":
        lo = np.full(B.shape[:-1], -np.inf)
        hi = np.full(B.shape[:-1], np.inf)
        for k in range(3):
            a = (p["min"][k] - B[..., k]) / v[k]
            b = (p["max"][k] - B[..., k]) / v[k]
            lo = np.maximum(lo, np.minimum(a, b))
            hi = np.minimum(hi, np.maximum(a, b))
    else:
        u = B[..., 0] - p["c"][0]
        w = B[..., 1] - p["c"][1]
        A = v[0] ** 2 + v[1] ** 2
        b = 2 * (u * v[0] + w * v[1])
        c = u * u + w * w - p["r"] ** 2
        disc = b * b - 4 * A * c
        sq = np.sqrt(np.maximum(disc, 0))
        za = (p["z"][0] - B[..., 2]) / v[2]
        zb = (p["z"][1] - B[..., 2]) / v[2]
        lo = np.maximum((-b - sq) / (2 * A), np.minimum(za, zb))
        hi = np.minimum((-b + sq) / (2 * A), np.maximum(za, zb))
        hi = np.where(disc < 0, -np.inf, hi)
    return np.where(lo <= hi, hi, -np.inf)


out = {}
for it in items:
    P = it["prims"]
    mins = np.min([p["min"] if p["t"] == "box" else [p["c"][0] - p["r"], p["c"][1] - p["r"], p["z"][0]] for p in P], 0)
    maxs = np.max([p["max"] if p["t"] == "box" else [p["c"][0] + p["r"], p["c"][1] + p["r"], p["z"][1]] for p in P], 0)
    ctr = (mins + maxs) / 2
    r = max(np.linalg.norm(maxs - mins) / 2, 0.02) * 1.08
    g = (np.arange(N) + 0.5) / N * 2 * r - r
    A, Bv = np.meshgrid(g, g)
    base = ctr + A[..., None] * e1 + Bv[..., None] * e2
    d = np.stack([nearest(p, base) for p in P])
    vis = np.isfinite(d.max(0))
    idx = d.argmax(0)
    out[it["id"]] = [int(((idx == j) & vis).sum()) for j in range(len(P))]
json.dump(out, open(sys.argv[2], "w"))
print(len(out))
