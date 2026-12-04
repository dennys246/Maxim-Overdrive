"""Delta 1's D6 recounted with step 5's exact laws (build checklist: "D6's counts recomputed with exact cylinders").

Delta 1 applied ``parts_overlap`` and ``parts_disconnected`` to the last attempt of every dev M1 pass of stage 1's
R-A3, S-A3 and R-A2 runs with cylinders approximated, and found 63%, 51% and 63% refused. This recounts them with
``solids.judge`` (exact per pair of kinds, subcell_solids.md §4.2, §8.4), and counts how often the tolerance decides
a pair or a spec's verdict: the relation at ``contact_tolerance_um`` against the relation at 0, for every pair of
every spec, and each spec's step 5 faults likewise. Run from
``spikes/``: ``python -m specgen1b.recount_d6``; it reads only stage 1's committed run records.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import geometry  # stage 1's, read-only
import protocol  # stage 1's, read-only

from specgen1b import solids
from specgen1b.instrument import load_instrument

RUNS = ("R-A3-dev.jsonl", "S-A3-dev.jsonl", "R-A2-dev.jsonl")
DELTA1 = {  # delta1_wire.md's table: (M1 passes, overlap, disconnected, either), cylinders approximated
    "R-A3-dev.jsonl": (1125, 643, 137, 713),
    "S-A3-dev.jsonl": (683, 325, 30, 345),
    "R-A2-dev.jsonl": (814, 453, 109, 514),
}


def _relation(a: geometry.Shape, b: geometry.Shape, tol: int) -> str:
    if solids.overlaps(a, b, tol=tol):
        return "overlap"
    return "touch" if solids.touches(a, b, tol=tol) else "apart"


def recount(path: Path, tol: int, arms_yaml: Any) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    decided: Counter[str] = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        if rec.get("kind") != "sample":
            continue
        last = rec["attempts"][-1]
        finish = "length" if last.get("context_overflow") else last["finish"]
        verdict, spec = protocol.classify(last["raw"], finish, rec["arm"], arms_yaml)
        if not verdict.m1_pass or spec is None:
            continue
        prims = protocol.authored(spec)
        assert prims is not None
        shapes = [geometry.shape(p) for p in prims]
        judged = solids.judge(shapes, tol=tol)
        at_zero = solids.judge(shapes, tol=0)
        counts["verdict_decided_by_tolerance"] += (bool(judged.overlapping), judged.disconnected) != (
            bool(at_zero.overlapping),
            at_zero.disconnected,
        )
        counts["m1_pass"] += 1
        counts["overlap"] += bool(judged.overlapping)
        counts["disconnected"] += bool(judged.disconnected)
        counts["either"] += bool(judged.overlapping or judged.disconnected)
        counts["has_cylinder"] += any(s.cyl is not None for s in shapes)
        for i in range(len(shapes)):
            for j in range(i + 1, len(shapes)):
                with_tol, without = _relation(shapes[i], shapes[j], tol), _relation(shapes[i], shapes[j], 0)
                if with_tol != without:
                    decided[f"{without}->{with_tol}"] += 1
        counts["pairs"] += len(shapes) * (len(shapes) - 1) // 2
    return {"counts": dict(counts), "tolerance_decides": dict(decided), "delta1": DELTA1[path.name]}


def main() -> int:
    tol, arms_yaml = load_instrument().contact_tolerance_um, protocol.load_arms()
    runs = Path(protocol.HERE) / "runs"
    report = {name: recount(runs / name, tol, arms_yaml) for name in RUNS}
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
