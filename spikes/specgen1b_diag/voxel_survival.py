"""How much of each final-test object the world holds at 0.1 m (post hoc, 2026-12-11; decides nothing).

For every scored attempt that passed M1, in every cell of stage 1b's final test, this script converts the reply as
step 2 does. It then counts the cells each primitive fills when stage 1's protocol places the object: the scene
offset, the 0.1 m truth grid, and `place`'s rule that a cell is the primitive's when the cell's centre lies inside
it. The counts show the gap `stage1b_brief.md` §1 names: labels judged exact shapes, and thin parts fill no cell.

Usage, from `spikes/` in a checkout of the runs' recorded tree, with this directory's parent on `PYTHONPATH`:
python -m specgen1b_diag.voxel_survival <runs dir> <out.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import protocol  # stage 1's
import yaml
from specgen1b.arms import arm
from specgen1b.faults import Fault
from specgen1b.instrument import load_instrument
from specgen1b.reply import convert

from simcore.core.imagination import _offset


def cells_per_primitive(raw: str, form: str, arms_yaml: dict[str, Any]) -> list[int]:
    inst = load_instrument()
    c = convert(
        json.loads(raw),
        form=form,
        reach_cm=inst.reach_cm,
        limit_cm=inst.limit_cm,
        functions=inst.functions,
        arms=arms_yaml,
    )
    assert not isinstance(c, Fault), c  # an M1 pass converted at step 2 when it ran
    prims = protocol.authored(c.spec)
    assert prims is not None
    grid = protocol.empty_grid()
    return [int(_offset(p, protocol.OFFSET_M).mask(grid).sum()) for p in prims]


def cell(path: Path, arms_yaml: dict[str, Any]) -> dict[str, Any]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    head, samples = rows[0], rows[1:]
    form = arm(head["arm"]).form if head["arm"] != "A3" else "r0"
    objects = prims = empty = losing = none = 0
    for s in samples:
        a = s["attempts"][s["scored"]]
        if not a["m1_pass"]:
            continue
        counts = cells_per_primitive(a["raw"], form, arms_yaml)
        objects += 1
        prims += len(counts)
        empty += sum(c == 0 for c in counts)
        losing += any(c == 0 for c in counts)
        none += all(c == 0 for c in counts)
    return {
        "m1_objects": objects,
        "primitives": prims,
        "primitives_without_a_cell": empty,
        "objects_losing_a_primitive": losing,
        "objects_without_a_cell": none,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    arms_yaml = yaml.safe_load(Path("specgen/arms.yaml").read_text(encoding="utf-8"))
    runs = Path(argv[0])
    files = sorted((runs / "test").glob("*.jsonl")) + sorted((runs / "test-c2").glob("*C2.jsonl"))
    out = {f.stem: cell(f, arms_yaml) for f in files}
    Path(argv[1]).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for name, r in out.items():
        print(
            f"{name}: {r['primitives_without_a_cell']}/{r['primitives']} primitives without a cell; "
            f"{r['objects_without_a_cell']}/{r['m1_objects']} objects without a cell"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
