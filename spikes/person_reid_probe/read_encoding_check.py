"""Read the A-world encoding check beside the online readings: does each A-world row 3's vector pass offline?

Standard library only:

    python3 -I spikes/person_reid_probe/read_encoding_check.py <check-out> <dest>
        --read stage2=<stage2-read> --run stage2=<stage2-out> [--read <plan>=<stage3-read> --run <plan>=<stage3-out>]
        [--partial]

Each plan the check ran is named twice: --read, the reader's output that read it (read_stage2.py's or
read_stage3.py's, for reading.csv and its partial flag), and --run, the run's own output (its plan listing and cell
files). Every check cell is joined to the run's cell and the reading row of the same index, and refused unless
- its kind and every setting are the run cell's and the reading row's;
- its replay (L-online-ideal's false-match and miss percentiles at checkfile.REPLAY_THRESHOLDS, recomputed
  from the check's own streams) equals the run cell's recorded columns, so the check's streams are the run's
  (review, executor S1 and D1, wire SF1);
- it was computed by the code, Maxim and plans check.json names.
A cell the check, the run or the reading lacks, or a reader output marked partial, is refused unless --partial,
which reads the rest and marks the outputs partial.

For a row-3 cell, row3_offline is "fails" when A-world's own vector fails Stage 1's offline verification (the band,
on the encoding layer's fine selection) and "passes" when it meets it. "fails" says the online layers were handed a
vector this offline rule can't separate either; it is not proof that no rule could (the EC picks a best match,
review bio S1). "passes" says our L-online-ideal (frozen first prototypes, no cache) loses what offline verification
finds; it says something about Maxim's EC only where that clusterer stands in for it (frozen cells whose gate is
silent), and it doesn't separate order effects from transitive merging (review, bio N2). Counts are per condition
(checkfile.condition): cells that differ only in the EC's mechanisms or units are replicates on other seeds. It
writes attribution.csv (one row per cell) and attribution.json (per condition, with the notes). It changes no §7
row; it sits beside read_stage2.py's world_row3_unattributed flag.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

# -I keeps the script's own directory off sys.path; the sibling modules are named here, nothing else.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cellfile
import checkfile
import read_stage2 as r2
import read_stage3 as r3

NOTES = (
    "row3_offline is read on the encoding layer's fine selection, like with like with row 3 (L-online-ideal on its "
    "fine selection; owner, 2026-11-26). encoding_ungained and features are the same vector without gain and in "
    "normalized feature space; with the e=0 cells and the place levels they separate gain, the embedding and the "
    "environment (review, bio S3). encoding_0.85 is the offline encoding at 0.85, the shipped world route's "
    "threshold (review, bio N1).",
    "row3_offline 'fails' says the online layers were handed a vector Stage 1's pairwise verification can't separate "
    "either; it is not proof that no rule could (Maxim's EC picks a best match). 'passes' says our L-online-ideal "
    "(frozen first prototypes, no cache) loses what offline verification finds; it speaks for Maxim's EC only where "
    "that clusterer stands in for it: frozen cells whose min_delta gate is silent (physical units or min_delta 0, "
    "gate rate at most 0.001 in Stage 2; with normalized inputs and min_delta 0.05 it fires on up to 0.38 of "
    "calls). It doesn't separate order effects from transitive merging (review, bio S1, N2, delta D2).",
    "The route is the probe's: a person's features inside Maxim's world modality, which Maxim does not ship. The "
    "places are synthetic: 'drawn' gives each encounter one of four places, changing every env sensor at once, "
    "where #1810's fire scenario changes one; 'fixed' ties a place to each person (the environment carries "
    "identity); 'shared' gives everyone one place, a static environment (the vendor's best case). Maxim is pinned "
    "at 0dd412e4 (review, bio S2).",
)
COLUMNS = ("index", "kind", "arm", "p", "e", "place", "n", "stress", "names", "ranges", "sigma_w", "centroid", "units")


def _pairs(specs: list[str], flag: str) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for spec in specs:
        name, _, path = spec.partition("=")
        if not name or not path or name in out:
            raise SystemExit(f"read_encoding_check: {flag} takes one <plan>=<dir> per plan, not {spec!r}")
        out[name] = Path(path)
    return out


def load_check(out: Path) -> list[dict]:
    """The check's cells, refused unless every one was computed by the code, Maxim and plans check.json names."""
    meta = checkfile.read(out / "check.json")
    cells = checkfile.read_cells(out / "cells")
    ran_by = (meta["code"], meta["maxim"], meta["stage3"])
    other = [checkfile.file_name(c["plan"], c["index"]) for c in cells if (c["code"], c["maxim"], c["plans"]) != ran_by]
    if not cells or other:
        raise SystemExit(f"read_encoding_check: no cells, or cells whose code, Maxim or plans differ: {other}")
    return cells


def load_reading(path: Path) -> tuple[dict[int, dict[str, str]], bool]:
    """reading.csv's A-world rows, and whether the reader that wrote it read a partial run."""
    flags = [path / name for name in ("triggers.json", "levels.json") if (path / name).exists()]
    if len(flags) != 1:
        raise SystemExit(f"read_encoding_check: {path} is neither read_stage2.py's output nor read_stage3.py's")
    partial = json.loads(flags[0].read_text()).get("partial", True)
    with (path / "reading.csv").open(newline="") as f:
        return {int(r["index"]): r for r in csv.DictReader(f) if r["arm"] == "world"}, bool(partial)


def load_run(path: Path) -> dict[int, r2.CellResult]:
    """The run's finished cells by index, through its own reader's rules (Stage 2's listing or Stage 3's)."""
    listings = [name for name in ("stage2_cells.json", "stage3_cells.json") if (path / name).exists()]
    if listings == ["stage2_cells.json"]:
        return {c.index: c for c in r2.load_cells(path, partial=True)[0]}
    if listings == ["stage3_cells.json"]:
        return {e["index"]: c for e, c in r3.load_planned(path, partial=True)[1]}
    raise SystemExit(f"read_encoding_check: {path} holds no one plan listing of Stage 2 or Stage 3")


def check_cell(cell: dict, run: r2.CellResult, row: dict[str, str]) -> None:
    """Refused unless the check cell is the run's cell and the reading row's, on the run's streams."""
    name = checkfile.file_name(cell["plan"], cell["index"])
    if set(cell["settings"]) != set(cellfile.SETTINGS):
        raise SystemExit(f"read_encoding_check: {name} doesn't name every setting")
    for other in (run.settings | {"kind": run.kind}, row):
        if cell["kind"] != other["kind"] or any(other[k] != v for k, v in cell["settings"].items()):
            raise SystemExit(f"read_encoding_check: {name} and the run's cell or reading row hold other cells")
    if set(cell["replay"]) != {str(t) for t in checkfile.REPLAY_THRESHOLDS}:  # an empty replay ties nothing (wire N5)
        raise SystemExit(f"read_encoding_check: {name}'s replay isn't at {checkfile.REPLAY_THRESHOLDS}")
    for t, rates in cell["replay"].items():
        want = {f"{k}_{tag}" for k in checkfile.REPLAY_RATES for _, tag in checkfile.REPLAY_PERCENTILES}
        if set(rates) != want:
            raise SystemExit(f"read_encoding_check: {name}'s replay at {t} isn't {sorted(want)}")
        recorded = {k: run.ideal.rate(float(t), k) for k in rates}
        if recorded != rates:
            raise SystemExit(f"read_encoding_check: {name}'s streams aren't the run's: at {t} {rates} vs {recorded}")


def attribute(cell: dict, row: dict[str, str]) -> dict[str, object]:
    layers = cell["layers"]
    out: dict[str, object] = {"plan": cell["plan"], **{k: row[k] for k in COLUMNS}, "reading": row["reading"]}
    for name, layer in layers.items():
        out[f"{name}_sel_fine"] = "/".join(map(str, layer["sel_fine"]))
        out[f"{name}_meets_band"] = layer["verdicts_fine"]["meets_band"]
        out[f"{name}_auc"] = layer["auc"]
    at = cell["thresholds"].index(0.85)
    curves = layers["encoding"]["curves"]
    out["encoding_0.85_false_match"], out["encoding_0.85_miss"] = curves["false_match_med"][at], curves["miss_med"][at]
    out["encoding_game_bar"] = layers["encoding"]["verdicts_fine"]["game_bar"]
    passes = layers["encoding"]["verdicts_fine"]["meets_band"]
    out["row3_offline"] = "" if row["reading"] != "3" else ("passes" if passes else "fails")
    out["condition"] = ";".join(f"{k}={v}" for k, v in checkfile.condition(cell["settings"]))
    return out


def _join_plan(plan: str, mine: dict[int, dict], read: Path, run: Path) -> tuple[list[dict[str, object]], list[str]]:
    readings, partial = load_reading(read)
    run_cells = load_run(run)
    missing = [f"{plan}: {read} is a partial read"] if partial else []
    rows = []
    world_runs = {i for i, c in run_cells.items() if c.settings["arm"] == "world"}  # wire N7
    for index in sorted(set(mine) | set(readings) | world_runs):
        if index not in mine or index not in readings or index not in run_cells:
            missing.append(checkfile.file_name(plan, index))
            continue
        check_cell(mine[index], run_cells[index], readings[index])
        rows.append(attribute(mine[index], readings[index]))
    return rows, missing


def join(cells: list[dict], reads: dict[str, Path], runs: dict[str, Path]) -> tuple[list[dict[str, object]], list[str]]:
    if set(reads) != set(runs) or {c["plan"] for c in cells} - set(reads):
        raise SystemExit("read_encoding_check: every plan of the check needs one --read and one --run")
    rows, missing = [], []
    for plan in sorted(reads):
        mine = {c["index"]: c for c in cells if c["plan"] == plan}
        got, lacking = _join_plan(plan, mine, reads[plan], runs[plan])
        rows += got
        missing += lacking
    return rows, missing


def by_condition(rows: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    groups: dict[str, list[dict[str, object]]] = defaultdict(list)
    for r in rows:
        groups[str(r["condition"])].append(r)
    out = {}
    for cond, mine in sorted(groups.items()):
        offline = Counter(str(r["row3_offline"]) for r in mine if r["row3_offline"])
        out[cond] = {"cells": len(mine), "readings": dict(Counter(str(r["reading"]) for r in mine))}
        out[cond] |= {"row3_offline": dict(offline), "cells_listed": [f"{r['plan']}_{r['index']}" for r in mine]}
    return out


def summary(conditions: dict[str, dict[str, object]]) -> dict[str, int]:
    """Conditions by what their row-3 replicates read offline: all fail, all pass, or mixed; and those with no row 3."""
    out: Counter[str] = Counter()
    for c in conditions.values():
        seen = set(c["row3_offline"])  # type: ignore[arg-type]
        out["no row 3" if not seen else ("mixed" if len(seen) > 1 else f"row 3, all {seen.pop()}")] += 1
    return dict(sorted(out.items()))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("check_out")
    ap.add_argument("dest")
    ap.add_argument("--read", action="append", default=[], required=True)
    ap.add_argument("--run", action="append", default=[], required=True)
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args(argv)
    check_out, dest = Path(args.check_out), Path(args.dest)
    rows, missing = join(load_check(check_out), _pairs(args.read, "--read"), _pairs(args.run, "--run"))
    if missing and not args.partial:
        raise SystemExit(
            f"read_encoding_check: {len(missing)} missing or partial (--partial reads the rest): {missing[:5]}"
        )
    if not rows:
        raise SystemExit("read_encoding_check: no cell could be joined")
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "attribution.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    conditions = by_condition(rows)
    notes = checkfile.read(check_out / "check.json")["notes"]
    body = {"notes": [*notes, *NOTES], "partial": bool(missing), "missing": missing, "summary": summary(conditions)}
    checkfile.write(dest / "attribution.json", body | {"conditions": conditions})
    for key, n in body["summary"].items():
        print(f"read_encoding_check: {n} conditions: {key}")
    print(f"read_encoding_check: {len(rows)} cells in {len(conditions)} conditions, {len(missing)} missing")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
