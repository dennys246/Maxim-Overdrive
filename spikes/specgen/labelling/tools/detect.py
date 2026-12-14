"""Compare the labelling renderer's painter-ordered isometric view with a per-pixel depth test. Prints item ids only."""

import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, ".")
import score, protocol, labelling
from labelling import _iso_faces, _COS30

RUNS = Path(sys.argv[1])
LAB = Path(sys.argv[2])
N = 220

samples = score.load(sorted(RUNS.glob("*-dev.jsonl")), protocol.load_arms(), "dev")
index = {s.key: s for s in samples}
key = {r["id"]: r for r in map(json.loads, (LAB / "key" / "key.jsonl").read_text().splitlines())}
sheet = [json.loads(l)["id"] for l in (LAB / "sheet.jsonl").read_text().splitlines()]


def inpoly(X, Y, poly):
    inside = np.zeros(X.shape, bool)
    n = len(poly)
    for k in range(n):
        (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % n]
        c = ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1 + 1e-300) + x1)
        inside ^= c
    return inside


def nearest(p, bx, by, bz):
    """Largest s with base + s*(1,1,1) inside p (nearest to the viewer), or -inf."""
    if isinstance(p, labelling.Box):
        lo = np.maximum.reduce([p.min_m[0] - bx, p.min_m[1] - by, p.min_m[2] - bz])
        hi = np.minimum.reduce([p.max_m[0] - bx, p.max_m[1] - by, p.max_m[2] - bz])
    else:
        (cx, cy), r, (z0, z1) = p.center_xy_m, p.radius_m, p.z_m
        u, v = bx - cx, by - cy  # (u+s)^2 + (v+s)^2 <= r^2
        a, b, c = 2.0, 2 * (u + v), u * u + v * v - r * r
        disc = b * b - 4 * a * c
        sq = np.sqrt(np.maximum(disc, 0))
        lo = np.maximum((-b - sq) / (2 * a), z0 - bz)
        hi = np.minimum((-b + sq) / (2 * a), z1 - bz)
        hi = np.where(disc < 0, -np.inf, hi)
    return np.where(lo <= hi, hi, -np.inf)


out = []
for rid in sheet:
    k = key[rid]
    prims = index[(k["model"], k["arm"], k["prompt_id"], k["seed"])].prims
    order = sorted(range(len(prims)), key=lambda j: sum(prims[j].centroid_m))
    faces = [(j, f) for j in order for f in _iso_faces(prims[j])]
    xs = [x for _, f in faces for x, _ in f]
    ys = [y for _, f in faces for _, y in f]
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    g = np.linspace(0, span, N)
    X, Y = np.meshgrid(min(xs) + g, min(ys) + g)
    painter = np.full(X.shape, -1)
    for j, f in faces:
        painter[inpoly(X, Y, f)] = j
    bxy = X / _COS30
    s2 = 2 * Y  # base point on z=0: x-y = X/cos30, x+y = 2Y
    bx, by, bz = (s2 + bxy) / 2, (s2 - bxy) / 2, np.zeros_like(X)
    depth = np.stack([nearest(p, bx, by, bz) for p in prims])
    truth = np.where(np.isfinite(depth.max(0)), depth.argmax(0), -1)
    both = (painter >= 0) & (truth >= 0)
    wrong = both & (painter != truth)
    # how far the wrongly shown primitive is from the true one (metres along the view axis)
    out.append((rid, len(prims), wrong.sum() / max((truth >= 0).sum(), 1)))
out.sort(key=lambda t: -t[2])
bad = [t for t in out if t[2] > 0.01]
print(
    f"items {len(out)}; isometric pixels showing the wrong primitive: >1% in {len(bad)}, >5% in {sum(t[2] > 0.05 for t in out)}, >0 in {sum(t[2] > 0 for t in out)}"
)
for rid, n, f in bad:
    print(f"  {rid}  primitives={n:2d}  wrong={100 * f:5.1f}%")

if len(sys.argv) > 3:  # dump images for the named ids: painter | per-pixel depth | difference
    import zlib, struct

    def png(path, rgb):
        h, w, _ = rgb.shape
        raw = b"".join(b"\0" + rgb[r].tobytes() for r in range(h))
        ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
        Path(path).write_bytes(
            b"\x89PNG\r\n\x1a\n"
            + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + ch(b"IDAT", zlib.compress(raw))
            + ch(b"IEND", b"")
        )

    pal = np.array(
        [
            [230, 25, 75],
            [60, 180, 75],
            [255, 225, 25],
            [0, 130, 200],
            [245, 130, 48],
            [145, 30, 180],
            [70, 240, 240],
            [240, 50, 230],
            [210, 245, 60],
            [250, 190, 212],
            [0, 128, 128],
            [170, 110, 40],
        ]
        * 4,
        np.uint8,
    )
    for rid in sys.argv[3].split(","):
        k = key[rid]
        prims = index[(k["model"], k["arm"], k["prompt_id"], k["seed"])].prims
        order = sorted(range(len(prims)), key=lambda j: sum(prims[j].centroid_m))
        faces = [(j, f) for j in order for f in _iso_faces(prims[j])]
        xs = [x for _, f in faces for x, _ in f]
        ys = [y for _, f in faces for _, y in f]
        span = max(max(xs) - min(xs), max(ys) - min(ys))
        g = np.linspace(0, span, 300)
        X, Y = np.meshgrid(min(xs) + g, min(ys) + g)
        painter = np.full(X.shape, -1)
        for j, f in faces:
            painter[inpoly(X, Y, f)] = j
        bxy = X / _COS30
        s2 = 2 * Y
        depth = np.stack([nearest(p, (s2 + bxy) / 2, (s2 - bxy) / 2, np.zeros_like(X)) for p in prims])
        truth = np.where(np.isfinite(depth.max(0)), depth.argmax(0), -1)
        img = lambda m: np.where((m >= 0)[..., None], pal[np.maximum(m, 0)], 255).astype(np.uint8)
        diff = np.where(
            ((painter != truth) & (painter >= 0) & (truth >= 0))[..., None], np.uint8([0, 0, 0]), 255
        ).astype(np.uint8)
        sep = np.full((300, 6, 3), 128, np.uint8)
        png(f"{Path(__file__).parent}/{rid}.png", np.concatenate([img(painter), sep, img(truth), sep, diff], 1))
        for j, p in enumerate(prims):
            print(
                rid,
                j,
                type(p).__name__,
                getattr(p, "min_m", None) or (p.center_xy_m, p.radius_m, p.z_m),
                getattr(p, "max_m", ""),
            )
