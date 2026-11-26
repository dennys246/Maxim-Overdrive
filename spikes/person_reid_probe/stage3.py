"""Stage 3 of the person re-identification probe: each triggered factor level, crossed (protocol §5).

§5: "A triggered factor is crossed with ranges, sigma_w and the mechanisms." The triggered levels come from
read_stage2.py's triggers.json. Each level is crossed over ranges {tight, loose} x sigma_w {0.1, 0.4} x centroid
{running, frozen} x min_delta {0.05, 0} x units {physical, normalized}, from its arm's centre (A-person's centre,
or A-world's as shipped, A6), at the level's own value: 32 cells a level. A cell whose settings equal a Stage 2
cell's is that cell, reused, not rerun. Run with the probe's Maxim venv, as Stage 2:

    <maxim-venv>/bin/python -E -s -W error spikes/person_reid_probe/stage3.py <triggers.json> <stage2-out> <out>
    ... --estimate    print each cell's estimated wall time from Stage 2's measured timings, and run nothing

The estimate is Stage 2's measured time for the cross cell with the same mechanisms, ranges and sigma_w at P = 20,
scaled by the ratio of the level's one-at-a-time cell to its arm's centre. Stage 2's times were measured on four to
five processes sharing one machine, so the estimate is for that load. §5: if a stage would take more than a day,
its plan goes back to the owner before it runs.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from dataclasses import asdict, fields, replace
from pathlib import Path

import population as popmod
import stage2
from stage2 import CENTRE, EXTENDED, WORLD_CENTRE, Cell

CROSS = {
    "ranges": ("tight", "loose"),
    "sigma_w": (0.1, 0.4),
    "centroid": ("running", "frozen"),
    "min_delta": (0.05, 0.0),
    "units": ("physical", "normalized"),
}
TIMING_KEY = ("arm", "centroid", "min_delta", "units", "ranges", "sigma_w")
NOTES = (
    "Stage 3 (§5): each triggered level (read_stage2.py's triggers.json) crossed over ranges, sigma_w and the "
    "three mechanisms (centroid, min_delta, units), 32 cells a level, from its arm's centre at the level's value. "
    "Other settings stay at the arm's centre (P = 20 unless P is the level).",
    "A cell whose settings, kind aside, equal a Stage 2 cell's is that cell, read from Stage 2's output; it is "
    "listed in stage3_cells.json as reused.",
    "Seeds come from the cell's description, kind 's3:<factor>=<value>' included, as in Stage 2.",
)


def _value(factor: str, text: str) -> object:
    """A trigger's value in its Cell field's type, read from the field's default."""
    default = {f.name: f.default for f in fields(Cell)}[factor]
    if isinstance(default, bool):
        if text not in ("True", "False"):
            raise SystemExit(f"stage3: {factor}={text} is not a bool")
        return text == "True"
    return type(default)(text)


def _settings(cell: Cell) -> tuple[object, ...]:
    return tuple(v for k, v in asdict(cell).items() if k != "kind")


def plan(triggered: list[dict[str, str]]) -> list[Cell]:
    """Every Stage 3 cell, once, in a fixed order."""
    out: list[Cell] = []
    seen: set[tuple[object, ...]] = set()
    for t in triggered:
        base = CENTRE if t["arm"] == "person" else WORLD_CENTRE
        level = {t["factor"]: _value(t["factor"], t["value"])}
        for combo in itertools.product(*CROSS.values()):
            cell = replace(base, kind=f"s3:{t['factor']}={t['value']}", **dict(zip(CROSS, combo, strict=True)))
            cell = replace(cell, **level)
            if _settings(cell) not in seen:
                seen.add(_settings(cell))
                out.append(cell)
    return out


def reused(cells: list[Cell]) -> dict[int, int]:
    """Stage 3 index -> Stage 2 index, for cells Stage 2 already ran with the same settings.

    When two Stage 2 cells share settings (A-world's one-at-a-time E = 0 and the as-shipped E = 0 cell), the
    first is reused: the one-at-a-time cell, whose level is the trigger.
    """
    by_settings: dict[tuple[object, ...], int] = {}
    for i, c in enumerate(stage2.cells()):
        by_settings.setdefault(_settings(c), i)
    return {i: by_settings[_settings(c)] for i, c in enumerate(cells) if _settings(c) in by_settings}


def _timings(stage2_out: Path) -> list[dict[str, object]]:
    with (stage2_out / "timing.jsonl").open() as f:
        return [json.loads(line) for line in f]


def estimate(cell: Cell, factor: str, timings: list[dict[str, object]]) -> float | None:
    """Estimated wall seconds, or None when Stage 2 has no timing to scale from."""
    me = asdict(cell)
    cross = [t for t in timings if t["kind"] == "cross" and t["p"] == 20 and all(t[k] == me[k] for k in TIMING_KEY)]
    level = [t for t in timings if t["kind"] == f"oat:{factor}={me[factor]}" and t["arm"] == me["arm"]]
    centre = [t for t in timings if t["kind"] == ("centre" if me["arm"] == "person" else "centre:world")]
    if not (cross and level and centre):
        return None
    return float(cross[0]["wall_s"]) * float(level[0]["wall_s"]) / float(centre[0]["wall_s"])


def _report_estimate(cells: list[Cell], skip: dict[int, int], timings: list[dict[str, object]]) -> None:
    total, unknown = 0.0, []
    for i, c in enumerate(cells):
        if i in skip:
            continue
        factor = c.kind[3:].split("=", 1)[0]
        est = estimate(c, factor, timings)
        if est is None:
            unknown.append(i)
        else:
            total += est
    print(f"stage3: {len(cells)} cells, {len(skip)} reused from Stage 2, {len(cells) - len(skip)} to run")
    print(f"stage3: estimated {total / 3600:.1f} h of one process at Stage 2's load; no estimate for {unknown}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("triggers")
    ap.add_argument("stage2_out")
    ap.add_argument("out")
    ap.add_argument("--estimate", action="store_true")
    ap.add_argument("--seeds", type=int, default=50)
    ap.add_argument("--shard", default="0/1", help="k/n: run every n-th cell from the k-th (parallel runs)")
    args = ap.parse_args(argv)
    triggered = json.loads(Path(args.triggers).read_text())["triggered"]
    cells, out = plan(triggered), Path(args.out)
    skip = reused(cells)
    if args.estimate:
        _report_estimate(cells, skip, _timings(Path(args.stage2_out)))
        return 0
    (out / "cells").mkdir(parents=True, exist_ok=True)
    listing = [{"index": i, **asdict(c), "reused_stage2_index": skip.get(i)} for i, c in enumerate(cells)]
    (out / "stage3_cells.json").write_text(json.dumps(listing, indent=1))
    (out / "implementation_notes.json").write_text(json.dumps([*stage2.IMPLEMENTATION_NOTES, *NOTES], indent=1))
    k, n_shards = (int(x) for x in args.shard.split("/"))
    todo = [(i, c) for i, c in enumerate(cells) if i not in skip][k::n_shards]
    ref = popmod.reference()
    for n, (index, cell) in enumerate(todo):
        path = out / "cells" / stage2._cell_file(index, cell)  # noqa: SLF001 - Stage 2's own file rule
        if path.exists():
            stage2._check_resumed(path, EXTENDED)  # noqa: SLF001 - as above
            print(f"stage3: cell {n + 1}/{len(todo)} {cell.kind} done already", flush=True)
            continue
        start = time.perf_counter()
        results = [stage2.run_seed(cell, s, ref, EXTENDED) for s in range(args.seeds)]
        wall = round(time.perf_counter() - start, 2)
        with (out / "timing.jsonl").open("a") as f:
            f.write(json.dumps({"index": index, **asdict(cell), "wall_s": wall, "seeds": args.seeds}) + "\n")
        if args.seeds == 50:
            stage2._write_cell(path, stage2.summarize(cell, results, EXTENDED))  # noqa: SLF001 - as above
        print(f"stage3: cell {n + 1}/{len(todo)} {cell.kind} {wall} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
