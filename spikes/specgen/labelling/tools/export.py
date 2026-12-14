"""Each sheet item's prompt, question and primitives (shape, material, colour only: no names, nothing from the key)."""

import json, sys
from pathlib import Path

sys.path.insert(0, ".")
import score, protocol, labelling
from simcore.core.scene import Box, Cylinder

RUNS, LAB, OUT = map(Path, sys.argv[1:4])
samples = score.load(sorted(RUNS.glob("*-dev.jsonl")), protocol.load_arms(), "dev")
index = {s.key: s for s in samples}
key = {r["id"]: r for r in map(json.loads, (LAB / "key" / "key.jsonl").read_text().splitlines())}
table = labelling.materials()
items = []
for row in map(json.loads, (LAB / "sheet.jsonl").read_text().splitlines()):
    k = key[row["id"]]
    prims = index[(k["model"], k["arm"], k["prompt_id"], k["seed"])].prims
    out = []
    for p in prims:
        rgb = list(table[p.material].color_rgb) if p.material in table else [255, 0, 255]
        if isinstance(p, Box):
            out.append({"t": "box", "min": list(p.min_m), "max": list(p.max_m), "mat": p.material, "rgb": rgb})
        elif isinstance(p, Cylinder):
            out.append(
                {"t": "cyl", "c": list(p.center_xy_m), "r": p.radius_m, "z": list(p.z_m), "mat": p.material, "rgb": rgb}
            )
        else:
            raise TypeError(type(p))
    items.append({"id": row["id"], "prompt": row["prompt"], "question": row.get("question"), "prims": out})
OUT.write_text(json.dumps(items), encoding="utf-8")
print(len(items), sum(len(i["prims"]) for i in items), sum(1 for i in items if i["question"]))
