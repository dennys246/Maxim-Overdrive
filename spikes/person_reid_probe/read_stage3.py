"""Read Stage 3 of the person re-identification probe against protocol §7, level by level.

Standard library only:

    python3 -I spikes/person_reid_probe/read_stage3.py <stage2-out> <stage3-out> <stage1_selected.csv> <dest>
    ... --partial    read the cells finished so far and report the rest as missing (a run in progress)

Stage 3 runs Stage 2's pipeline on new cells, with no controls of its own, so it stands only if Stage 2's controls
passed; it refuses otherwise. Each cell in stage3.py's plan (stage3_cells.json) is read from Stage 3's output, or
from Stage 2's when the plan reuses a Stage 2 cell, and a file whose settings differ from the plan's is refused.
Every cell is read with read_stage2.py's rules. Each is paired with its counterpart: the Stage 2 cross cell with the
same settings except the triggered factor, which is at its arm's centre value. The pairs are the interaction §5's
Stage 3 is for. It writes reading.csv and levels.json under <dest>.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

# -I keeps the script's own directory off sys.path; the sibling reader is named here, nothing else.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import read_stage2 as r2


def _as_csv(value: object) -> str:
    """A plan value as Stage 2's cell files print it (Python's str, None as empty)."""
    return "" if value is None else str(value)


def _file(cells_dir: Path, index: int) -> Path | None:
    found = sorted(cells_dir.glob(f"{index:03d}_*.csv"))
    if len(found) > 1:
        raise SystemExit(f"read_stage3: two files for cell {index} in {cells_dir}")
    return found[0] if found else None


def load_planned(stage2_out: Path, stage3_out: Path) -> tuple[list[tuple[dict, r2.CellResult]], list[int]]:
    """(plan entry, cell) for every planned cell with a file, and the indices without one."""
    plan = json.loads((stage3_out / "stage3_cells.json").read_text())
    found, missing = [], []
    for entry in plan:
        reused = entry["reused_stage2_index"]
        where, index = (stage2_out, reused) if reused is not None else (stage3_out, entry["index"])
        path = _file(where / "cells", index)
        if path is None:
            missing.append(entry["index"])
            continue
        cell = r2.load_cell(path)
        expected = {k: _as_csv(entry[k]) for k in r2.SETTINGS}
        if cell.settings != expected:
            diff = {k: (cell.settings[k], expected[k]) for k in r2.SETTINGS if cell.settings[k] != expected[k]}
            raise SystemExit(f"read_stage3: {path.name} doesn't hold planned cell {entry['index']}: {diff}")
        found.append((entry, cell))
    return found, missing


def _factor(entry: dict) -> tuple[str, str]:
    factor, value = entry["kind"][3:].split("=", 1)
    return factor, value


def counterparts(stage2_out: Path) -> tuple[dict[tuple[str, ...], r2.CellResult], dict[str, r2.CellResult]]:
    """Stage 2's cross cells by settings, and each arm's centre."""
    cross, centres = {}, {}
    for path in sorted((stage2_out / "cells").glob("*.csv")):
        cell = r2.load_cell(path)
        if cell.kind == "cross":
            cross[tuple(cell.settings[k] for k in r2.SETTINGS)] = cell
        for arm, kind in r2.CENTRES.items():
            if cell.kind == kind:
                centres[arm] = cell
    return cross, centres


def counterpart_of(
    cell: r2.CellResult, factor: str, cross: dict[tuple[str, ...], r2.CellResult], centres: dict[str, r2.CellResult]
) -> r2.CellResult | None:
    base = {**cell.settings, factor: centres[cell.settings["arm"]].settings[factor]}
    return cross.get(tuple(base[k] for k in r2.SETTINGS))


def _levels(rows: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    by_level: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        by_level[f"{row['arm']}:{row['factor']}={row['value']}"].append(row)
    out = {}
    for level, mine in sorted(by_level.items()):
        paired = [m for m in mine if m["counterpart_reading"] != ""]
        deltas = [float(m["shipped_score_delta"]) for m in paired]
        out[level] = {
            "cells": len(mine),
            "readings": dict(sorted(Counter(str(m["reading"]) for m in mine).items())),
            "counterpart_to_level": dict(Counter(f"{m['counterpart_reading']}->{m['reading']}" for m in paired)),
            "unpaired": [m["stage3_index"] for m in mine if m["counterpart_reading"] == ""],
            "shipped_score_delta_median": statistics.median(deltas) if deltas else None,
        }
    return out


def read(stage2_out: Path, stage3_out: Path, stage1: dict[tuple[str, ...], str]) -> tuple[list[dict], list[int]]:
    found, missing = load_planned(stage2_out, stage3_out)
    cross, centres = counterparts(stage2_out)
    rows = []
    for entry, cell in found:
        factor, value = _factor(entry)
        row = {"stage3_index": entry["index"], "reused_stage2_index": entry["reused_stage2_index"]}
        row |= {"factor": factor, "value": value, **r2.reading_row(cell, stage1)}
        other = counterpart_of(cell, factor, cross, centres)
        row["counterpart_index"] = "" if other is None else other.index
        row["counterpart_reading"] = "" if other is None else r2.reading_row(other, stage1)["reading"]
        delta = None if other is None else cell.shipped.score("extended") - other.shipped.score("extended")
        row["shipped_score_delta"] = "" if delta is None else round(delta, 4)
        rows.append(row)
    return rows, missing


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage2_out")
    ap.add_argument("stage3_out")
    ap.add_argument("stage1_csv")
    ap.add_argument("dest")
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args(argv)
    stage2_out, stage3_out, dest = Path(args.stage2_out), Path(args.stage3_out), Path(args.dest)
    failed = r2.check_controls(stage2_out)
    if failed:
        print("read_stage3: VOID, a Stage 2 control failed:", failed)
        return 1
    rows, missing = read(stage2_out, stage3_out, r2.load_stage1(Path(args.stage1_csv)))
    if missing and not args.partial:
        print(f"read_stage3: {len(missing)} planned cells have no file; --partial reads the rest")
        return 1
    dest.mkdir(parents=True, exist_ok=True)
    r2._write_csv(dest / "reading.csv", rows)  # noqa: SLF001 - the Stage 2 reader's own writer
    levels = _levels(rows)
    (dest / "levels.json").write_text(json.dumps({"missing": missing, "levels": levels}, indent=1))
    for level, summary in levels.items():
        print(f"read_stage3: {level} {summary['readings']} from {summary['counterpart_to_level']}")
    print(f"read_stage3: {len(rows)} cells read, {len(missing)} missing")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
