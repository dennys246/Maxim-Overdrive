"""Stage 3 of the person re-identification probe: each triggered factor level, crossed (protocol §5).

§5: "A triggered factor is crossed with ranges, sigma_w and the mechanisms." The triggered levels are
read_stage2.py's triggers.json, as the owner's §10 rulings narrow and order them (`stage3/triggers.json`: the
levels to run, in order, and `not_run`). Each level is crossed over Stage 2's levels of ranges x sigma_w x centroid
x min_delta x units (stage2.MECHANISMS), from its arm's centre (A-person's centre, or A-world's as shipped, A6), at
the level's own value: 32 cells a level, every one run here on Stage 3's own seeds. Run with the probe's Maxim
venv, as Stage 2:

    <maxim-venv>/bin/python -E -s -W error spikes/person_reid_probe/stage3.py <triggers.json> <stage2-read>
        <stage2-out> <out> [--estimate] [--seeds N] [--shard k/n] [--indices i,j,...]

<stage2-read> is read_stage2.py's output directory: its triggers.json must equal the run's levels plus `not_run`,
and Stage 2's controls must have passed. ``--estimate`` prints the plan's estimated time from Stage 2's measured
timings and runs nothing; ``--indices`` runs only the named cells (cells rerun alone). §5: if a stage would take
more than a day, its plan goes back to the owner before it runs.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from dataclasses import asdict, fields, replace
from pathlib import Path

import cellfile
import population as popmod
import read_stage2
import stage2
from stage2 import CENTRE, EXTENDED, WORLD_CENTRE, Cell

ORDER = ("ranges", "sigma_w", "centroid", "min_delta", "units")  # the plan's order; changing it moves every index
CROSS = {k: stage2.MECHANISMS[k] for k in ORDER}
LEVEL_FACTORS = ("n", "p", "stress", "twins", "names", "e", "place")  # Stage 2's one-at-a-time factors
CENTRES = {"person": CENTRE, "world": WORLD_CENTRE}
NOTES = (
    "Stage 3 (§5): each level in stage3/triggers.json crossed over ranges, sigma_w and the three mechanisms "
    "(centroid, min_delta, units) at Stage 2's levels, 32 cells a level, from its arm's centre at the level's "
    "value. Other settings stay at the arm's centre (P = 20 unless P is the level).",
    "Every cell runs here, on seeds from its own description (kind 's3:<factor>=<value>' included). No Stage 2 "
    "cell is reused: the one cell a level shares with Stage 2 is the draw that made the level trigger, so reusing "
    "it would carry that selection into Stage 3 (review, determinism SHOULD-FIX 2; owner, 2026-11-26).",
    "Each cell's timing line records the sha256 of the probe modules its process imported (stage2.code_version, "
    "hashed at import). Cells computed before that field existed record no code; the reader labels them "
    "unrecorded, and provenance.txt names the commit they ran at (review, determinism NIT-D).",
)


def _value(factor: str, text: str) -> object:
    """A trigger's value in its Cell field's type, read from the field's default."""
    default = {f.name: f.default for f in fields(Cell)}[factor]
    if isinstance(default, bool):
        if text not in ("True", "False"):
            raise SystemExit(f"stage3: {factor}={text} is not a bool")
        return text == "True"
    return type(default)(text)


def _level(t: dict[str, str]) -> dict[str, object]:
    """One trigger, checked: a known arm, a one-at-a-time factor, and a value that isn't its centre's."""
    if t.get("arm") not in CENTRES or t.get("factor") not in LEVEL_FACTORS:
        raise SystemExit(f"stage3: {t} is not a one-at-a-time level of a known arm")
    value = _value(t["factor"], t["value"])
    if getattr(CENTRES[t["arm"]], t["factor"]) == value:
        raise SystemExit(f"stage3: {t} is its arm's centre value, not a level")
    return {t["factor"]: value}


def plan(triggered: list[dict[str, str]]) -> list[Cell]:
    """Every Stage 3 cell, in a fixed order; refused if two levels would plan the same cell."""
    out: list[Cell] = []
    seen: set[tuple[object, ...]] = set()
    for t in triggered:
        level = _level(t)
        for combo in itertools.product(*CROSS.values()):
            crossed = dict(zip(CROSS, combo, strict=True))
            cell = replace(CENTRES[t["arm"]], kind=f"s3:{t['factor']}={t['value']}", **crossed)
            cell = replace(cell, **level)
            key = tuple(stage2.cell_settings(cell).values())
            if key in seen:
                raise SystemExit(f"stage3: two levels plan the same cell ({cell.kind})")
            seen.add(key)
            out.append(cell)
    return out


def load_triggers(path: Path, stage2_read: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """The run's levels and the ruled-out ones, refused unless together they are the Stage 2 reader's triggers."""
    body = json.loads(path.read_text())
    run, not_run = body["triggered"], body.get("not_run", [])
    reader_body = json.loads((stage2_read / "triggers.json").read_text())
    if reader_body.get("partial", True):
        raise SystemExit(f"stage3: {stage2_read}/triggers.json is from a partial read of Stage 2, or predates the flag")
    reader = reader_body["triggered"]
    as_set = {(t["arm"], t["factor"], t["value"]) for t in (*run, *not_run)}
    if as_set != {(t["arm"], t["factor"], t["value"]) for t in reader} or len(as_set) != len(run) + len(not_run):
        raise SystemExit(f"stage3: {path} is not {stage2_read}/triggers.json split into levels run and not run")
    return run, not_run


def _timings(stage2_out: Path) -> list[dict[str, object]]:
    with (stage2_out / "timing.jsonl").open() as f:
        return [json.loads(line) for line in f]


def estimate(cell: Cell, factor: str, timings: list[dict[str, object]]) -> float | None:
    """Estimated wall seconds at Stage 2's load, or None when Stage 2 has no timing to scale from.

    Stage 2's measured time for the cross cell with the same mechanisms, ranges and sigma_w at P = 20, scaled by
    the level's one-at-a-time cell over its arm's centre. Stage 2 ran four to five processes on one machine; the
    first 68 Stage 3 cells took 0.48 of this estimate (measured on the mini, 2026-11-26).
    """
    me = asdict(cell)
    same = ("arm", *ORDER)
    cross = [t for t in timings if t["kind"] == "cross" and t["p"] == 20 and all(t[k] == me[k] for k in same)]
    level = [t for t in timings if t["kind"] == f"oat:{factor}={me[factor]}" and t["arm"] == me["arm"]]
    centre = [t for t in timings if t["kind"] == CENTRES[cell.arm].kind]
    if not (cross and level and centre):
        return None
    return float(cross[0]["wall_s"]) * float(level[0]["wall_s"]) / float(centre[0]["wall_s"])


def _report_estimate(cells: list[Cell], timings: list[dict[str, object]]) -> None:
    total, unknown = 0.0, []
    for i, c in enumerate(cells):
        est = estimate(c, c.kind[3:].split("=", 1)[0], timings)
        if est is None:
            unknown.append(i)
        else:
            total += est
    print(f"stage3: {len(cells)} cells; estimated {total / 3600:.1f} h of one process at Stage 2's load")
    print(f"stage3: no estimate for {unknown}")


def _listing(cells: list[Cell]) -> list[dict[str, object]]:
    def entry(i: int, c: Cell) -> dict[str, object]:
        factor, value = c.kind[3:].split("=", 1)
        return cellfile.listing_entry(i, c.kind, asdict(c), factor=factor, value=value)

    return [entry(i, c) for i, c in enumerate(cells)]


def _todo(cells: list[Cell], shard: str, indices: str | None) -> list[tuple[int, Cell]]:
    if indices is not None:
        wanted = [int(x) for x in indices.split(",")]
        if any(not 0 <= i < len(cells) for i in wanted):
            raise SystemExit("stage3: --indices names a cell outside the plan")
        return [(i, cells[i]) for i in wanted]
    k, n_shards = (int(x) for x in shard.split("/"))
    return list(enumerate(cells))[k::n_shards]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    for name in ("triggers", "stage2_read", "stage2_out", "out"):
        ap.add_argument(name)
    ap.add_argument("--estimate", action="store_true")
    ap.add_argument("--seeds", type=int, default=50)
    ap.add_argument("--shard", default="0/1", help="k/n: run every n-th cell from the k-th (parallel runs)")
    ap.add_argument("--indices", default=None, help="comma-separated cell indices to run alone")
    args = ap.parse_args(argv)
    run, not_run = load_triggers(Path(args.triggers), Path(args.stage2_read))
    cells, out = plan(run), Path(args.out)
    if args.estimate:
        _report_estimate(cells, _timings(Path(args.stage2_out)))
        return 0
    failed = read_stage2.check_controls(Path(args.stage2_out))
    if failed:
        raise SystemExit(f"stage3: Stage 2 is void, a control failed: {failed}")
    (out / "cells").mkdir(parents=True, exist_ok=True)
    header = {"stage": 3, "triggered": run, "not_run": not_run}
    cellfile.write_listing(out / "stage3_cells.json", _listing(cells), **header)
    (out / "implementation_notes.json").write_text(json.dumps([*stage2.IMPLEMENTATION_NOTES, *NOTES], indent=1))
    todo, ref = _todo(cells, args.shard, args.indices), popmod.reference()
    for n, (index, cell) in enumerate(todo):
        ran = stage2.run_cell(out, index, cell, grid=EXTENDED, seeds=args.seeds, ref=ref)
        print(f"stage3: cell {n + 1}/{len(todo)} {cell.kind} {'ran' if ran else 'done already'}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
