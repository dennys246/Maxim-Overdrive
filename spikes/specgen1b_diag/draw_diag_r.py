"""Draw the post-hoc diagnostic set `diag-r` from stage 1b's final-test labels and build its labelling page.

What it is for (owner, 2026-12-11): before decomposition's brief, learn why R's objects were judged "partly" or "no".
It decides nothing about stage 1b (its rule is decided in stage1b_results.md); it informs the next brief.

The draw: 15 items from each of R's B0 to B3, among the test items the owner labelled "partly" or "no", by one seeded
generator, then shuffled and renamed d01 to d60 so the page stays blind to arm. The page is stage 1b's frozen
`labelpage`, unchanged; the frozen label-set rule admits only `test` and `kNN`, so this script widens it to `diag-r`
for its own process only and touches no frozen file.

Usage, from `spikes/`: python -m specgen1b_diag.draw_diag_r <stage 1b test label dir> <out dir>
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np
from specgen1b import labelpage, labels

SEED = 20261211
PER_ARM = 15
ARMS = ("B0", "B1", "B2", "B3")
SET = "diag-r"


def _rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()][1:]


def draw(test_dir: Path) -> list[dict[str, Any]]:
    """The 60 drawn items, in page order, each with its test id, arm and the owner's test label."""
    key = {r["id"]: r for r in _rows(test_dir / "key" / "key.jsonl")}
    said = {r["id"]: r["label"] for r in _rows(test_dir / "labels.jsonl")}
    rng = np.random.default_rng(SEED)
    picked: list[dict[str, Any]] = []
    for arm in ARMS:
        weak = (i for i, k in key.items() if k["model"] == "R" and k["arm"] == arm and said[i] in ("partly", "no"))
        pool = sorted(weak)
        for i in rng.choice(pool, size=PER_ARM, replace=False):
            picked.append({"test_id": str(i), "arm": arm, "test_label": said[str(i)]})
    order = rng.permutation(len(picked))
    return [dict(picked[j], id=f"d{n + 1:02d}") for n, j in enumerate(order)]


def write(test_dir: Path, out: Path) -> None:
    items = {r["id"]: r for r in _rows(test_dir / "items.jsonl")}
    drawn = draw(test_dir)
    (out / "key").mkdir(parents=True, exist_ok=True)
    head = {"kind": "header", "format": labelpage.ITEMS_FORMAT, "version": labels.VERSION, "label_set": SET}
    lines = [head] + [
        {"id": d["id"], "prompt": items[d["test_id"]]["prompt"], "prims": items[d["test_id"]]["prims"]} for d in drawn
    ]
    (out / "items.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    key_head = {"kind": "header", "format": "specgen1b-diag-key", "version": 1, "label_set": SET, "seed": SEED}
    (out / "key" / "key.jsonl").write_text("".join(json.dumps(x) + "\n" for x in [key_head, *drawn]), encoding="utf-8")
    labels.SET_NAME = re.compile(r"^(test|k[0-9]{2}|diag-r)$")  # this process only; see the module docstring
    (out / "label.html").write_text(labelpage.build(out / "items.jsonl"), encoding="utf-8")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    write(Path(argv[0]), Path(argv[1]))
    print(f"diag-r: {PER_ARM * len(ARMS)} items written to {argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
