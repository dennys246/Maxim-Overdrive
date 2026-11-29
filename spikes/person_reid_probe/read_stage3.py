"""Read Stage 3 of the person re-identification probe against protocol §7, level by level.

Standard library only:

    python3 -I spikes/person_reid_probe/read_stage3.py <stage2-out> <stage3-out> <stage1_selected.csv> <dest>
    ... --partial    read the cells finished so far and report the rest as missing (a run in progress)

Stage 3 runs Stage 2's pipeline on new cells, with no controls of its own, so it stands only if Stage 2's controls
passed; it refuses otherwise. Every cell in stage3.py's plan listing (stage3_cells.json) is read from Stage 3's
output through read_stage2.py's rules, and a file that doesn't hold its listed cell is refused. Each is paired
with its counterpart, the Stage 2 cross cell with the same settings except the level's factor, which is at its
arm's centre value; every planned cell has one by construction, so a cell without one is refused. The pairs are
the interaction §5's Stage 3 is for. It writes reading.csv and levels.json under <dest>; levels.json also lists
the triggered levels the owner ruled out (not_run) and the code versions the cells were computed by.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

# -I keeps the script's own directory off sys.path; the sibling modules are named here, nothing else.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cellfile
import read_stage2 as r2

NOTES = (
    "Stage 3 levels are read with the Stage 2 reader's rules and notes, above. world:place=fixed is a place per "
    "person (the environment tied to identity), not the vendor case. A-world cells with a running centroid are "
    "Maxim's unmeasured configuration for the world channel, not the channel as shipped.",
)


def load_planned(stage3_out: Path, *, partial: bool) -> tuple[dict, list[tuple[dict, r2.CellResult]], list[int]]:
    """The listing, (entry, cell) for every listed cell with a file, and the listed cells without one."""
    listing = cellfile.read_listing(stage3_out / "stage3_cells.json")
    levels = {(t["arm"], t["factor"], t["value"]) for t in listing["triggered"]}
    planned = {(e["settings"]["arm"], e["factor"], e["value"]) for e in listing["cells"]}
    if planned != levels:
        raise SystemExit(f"read_stage3: the listing's cells plan {planned ^ levels} apart from its levels")
    per_level = Counter((e["settings"]["arm"], e["factor"], e["value"]) for e in listing["cells"])
    settings = Counter(tuple(e["settings"].values()) for e in listing["cells"])
    if len(set(per_level.values())) != 1 or max(settings.values()) > 1:
        raise SystemExit(f"read_stage3: the listing's levels are uneven or repeat a cell: {dict(per_level)}")
    wrong = [e["index"] for e in listing["cells"] if e["settings"][e["factor"]] != e["value"]]
    if wrong:
        raise SystemExit(f"read_stage3: listing entries whose value isn't their setting: {wrong}")
    files, missing = cellfile.planned_files(stage3_out / "cells", listing)
    if missing and not partial:
        raise SystemExit(f"read_stage3: {len(missing)} planned cells have no file; --partial reads the rest")
    found = [(e, r2.load_cell(files[e["index"]], e)) for e in listing["cells"] if e["index"] in files]
    return listing, found, missing


def counterpart_of(
    cell: r2.CellResult, factor: str, cross: dict[tuple[str, ...], r2.CellResult], centres: dict[str, r2.CellResult]
) -> r2.CellResult:
    base = {**cell.settings, factor: centres[cell.settings["arm"]].settings[factor]}
    other = cross.get(tuple(base[k] for k in r2.SETTINGS))
    if other is None:
        raise SystemExit(f"read_stage3: Stage 3 cell {cell.index} has no Stage 2 counterpart")
    return other


def _levels(rows: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    by_level: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        by_level[f"{row['arm']}:{row['factor']}={row['value']}"].append(row)
    out = {}
    for level, mine in sorted(by_level.items()):
        deltas = [float(m["shipped_score_delta"]) for m in mine]  # type: ignore[arg-type]
        moves = Counter(f"{m['counterpart_reading']}->{m['reading']}" for m in mine)
        out[level] = {
            "cells": len(mine),
            "readings": r2.readings_summary(mine),
            "counterpart_to_level": dict(sorted(moves.items())),
            "shipped_score_delta_median": statistics.median(deltas),
            "code_versions": dict(sorted(Counter(str(m["code"]) for m in mine).items())),
        }
    return out


def read(stage2_out: Path, stage3_out: Path, stage1: dict, *, partial: bool) -> tuple[dict, list[dict], list[int]]:
    listing, found, missing = load_planned(stage3_out, partial=partial)
    stage2_cells, _ = r2.load_cells(stage2_out, partial=False)  # Stage 3 stands on a complete Stage 2
    cross = {tuple(c.settings[k] for k in r2.SETTINGS): c for c in stage2_cells if c.kind == "cross"}
    centres, versions = r2.centres_of(stage2_cells), r2.code_versions(stage3_out)
    grids = {tuple(c.shipped.rates) for c in stage2_cells} | {tuple(c.shipped.rates) for _, c in found}
    if len(grids) > 1:
        raise SystemExit("read_stage3: Stage 3's cells and Stage 2's ran on different shipped grids")
    rows = []
    for entry, cell in found:
        other = counterpart_of(cell, entry["factor"], cross, centres)
        row: dict[str, object] = {"factor": entry["factor"], "value": entry["value"], **r2.reading_row(cell, stage1)}
        row |= {"counterpart_index": other.index, "counterpart_reading": r2.reading_row(other, stage1)["reading"]}
        row["shipped_score_delta"] = round(cell.shipped.score("extended") - other.shipped.score("extended"), 4)
        row["code"] = versions.get(cell.index, "no timing line")
        rows.append(row)
    return listing, rows, missing


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    for name in ("stage2_out", "stage3_out", "stage1_csv", "dest"):
        ap.add_argument(name)
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args(argv)
    stage2_out, stage3_out, dest = Path(args.stage2_out), Path(args.stage3_out), Path(args.dest)
    failed = r2.check_controls(stage2_out)
    if failed:
        print("read_stage3: VOID, a Stage 2 control failed:", failed)
        return 1
    stage1 = r2.load_stage1(Path(args.stage1_csv))
    listing, rows, missing = read(stage2_out, stage3_out, stage1, partial=args.partial)
    dest.mkdir(parents=True, exist_ok=True)
    r2.write_csv(dest / "reading.csv", rows)
    levels = _levels(rows)
    body = {"notes": [*r2.NOTES, *NOTES], "partial": bool(missing), "missing": missing}
    body |= {"not_run": listing["not_run"], "levels": levels}
    (dest / "levels.json").write_text(json.dumps(body, indent=1))
    for level, summary in levels.items():
        print(f"read_stage3: {level} {summary['readings']} from {summary['counterpart_to_level']}")
    print(f"read_stage3: {len(rows)} cells read, {len(missing)} missing; not run: {listing['not_run']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
