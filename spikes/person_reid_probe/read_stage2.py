"""Read Stage 2 of the person re-identification probe against protocol §7, and evaluate §5's Stage 3 trigger.

Protocol: docs/design/research/person_reid_probe/protocol.md (frozen at c9b3070, amendments and rulings in §10).
Standard library only, so any Python runs it:

    python3 -I spikes/person_reid_probe/read_stage2.py <stage2-out> <stage1_selected.csv> <dest> [--partial]

It refuses to read anything if a control failed (§6: the run is void), and refuses a cell file the plan listing
(stage2_cells.json) doesn't name or that doesn't hold its listed cell. A listed cell without a file is refused
too, unless --partial, which reads the rest and marks every output partial. It writes, under <dest>:
- reading.csv: one row per cell with its §7 row, the selections and bars it was read on, and flags;
- comparisons.json: every Stage 2 comparison §5 says is reported (one at a time against the arm's centre, and
  each crossed factor as paired cells, per arm);
- triggers.json: the factor levels §5's rule triggers, which stage3.py checks its levels against.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

# -I keeps the script's own directory off sys.path; the sibling format module is named here, nothing else.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cellfile

STAGE1_KEY = ("n_features", "ranges", "sigma_w", "twins", "stress", "names")
CONDITION = ("n", "ranges", "sigma_w", "twins", "stress", "names")  # the same key, in Stage 2's names
SETTINGS = cellfile.SETTINGS
CROSSED = ("centroid", "min_delta", "units", "ranges", "sigma_w", "p")
BARS = ("meets_band", "meets_well", "game_bar")
SELECTIONS = ("protocol", "extended", "fine", "at_0.85")
CENTRES = cellfile.CENTRE_KINDS
TOP, BOTTOM = 0.999, 0.70  # the extended grid's ends
BAND = 0.20

NOTES = (
    "Rows 1 and 2 come from Stage 1's fine reading of the same condition (N, ranges, sigma_w, twins, stress, name "
    "set), read at Stage 1's P = 100. stage1_row_protocol and stage1_row_flip carry Stage 1's protocol-grid "
    "reading: where they differ, the grid alone decides whether the cell is row 1. Cells whose Stage 1 condition "
    "is row 1 (clothing stress) read row 1 whatever Stage 2 or 3 measures.",
    "Row 3 compares L-online-ideal with L-encoding like with like: both on their fine selection (L-encoding is "
    "Stage 1's row_fine; owner, 2026-11-26, §10). Rows 4 to 6 compare L-online-ideal and L-shipped on the extended "
    "selection (A4). ideal_fine_only marks a cell whose ideal meets the band on its fine selection but not on "
    "extended: its row 4, 5 or 6 rests on L-shipped's extended grid, which has no threshold between 0.90 and "
    "0.95. Row 5 is L-shipped meeting the band at its extended pair but not at the fixed 0.85 pair; row 6 is "
    "meeting it at the 0.85 pair (§3). shipped_0.85_only marks a cell that fails at its extended pair and meets at "
    "0.85; by the first-row rule it reads row 4.",
    "The first row that holds is the reading (§7). Row 7 is unreachable that way: an ideal failure is row 3 "
    "whatever L-shipped does. Cells where L-shipped meets and L-online-ideal doesn't (row 7's own example) are "
    "flagged row7_example and counted apart in every summary; the reading keeps the literal row (owner, "
    "2026-11-26). In running-centroid cells, L-online-ideal (frozen first prototypes) is a different algorithm "
    "from L-shipped, not a bound on it, so a row 3 or 4 there can't separate online clustering from the "
    "centroid policy.",
    "A-world's rows 1 and 2 are its person features' (Stage 1 has no environment and no gain), so an A-world "
    "failure of the encoding itself, the person features summed with the environment into one vector, cannot "
    "read row 2 and falls through to row 3. A-world's row 3 does not say the EC's online decision is the limit "
    "(review, bio-faithful B1); world_row3_unattributed marks each such cell until the offline check of A-world's "
    "own vector is run.",
    "A-world's numbers are conditional on this probe's environment: 4 places, each environment sensor uniform on "
    "its range per place, jitter 0.02, a place drawn per encounter. 'place=fixed' is a place per person, so the "
    "environment is tied to identity; it is not the #1810 vendor case. 'place=shared' is one place for everyone "
    "with a static environment: the vendor's best case, not #1810's scenario, in which the world channel changes "
    "between encounters (the fire is put out), as 'drawn' does. The paired 'arm' comparison is not computed: "
    "A-person and A-world differ in gain, environment and place at once.",
    "A pair at an end of the extended grid (0.998/0.999, or 0.70/0.75) is a bound, flagged per layer. "
    "ideal_fine is L-online-ideal's pair on its fine grid (0.500 to 0.999), which says whether a threshold past a "
    "bottom bound does better.",
    "gained_pair_above_0.85 marks a gained cell read at rows 5 or 6, away from a bound, whose L-shipped pair "
    "lies above 0.85: §5's A5 direction "
    "(Maxim's L11 A5 is gain plus the scaled threshold 1 - 0.30/N, above 0.85 for N >= 3; Maxim 0dd412e4, "
    "docs/limits/l11_sensor_dilution.md). gained_pair_below_0.85 marks the other direction, which L11 never "
    "measured, so it says nothing about A5.",
    "shipped_0.85_worst is the worse of L-shipped's median false-match and miss over the fixed 0.85 pair; "
    "shipped_0.85_band_in_seed_range says whether the band (0.20) lies inside that rate's 10th-90th seed range, "
    "a reading that seeds or the sensor-name salt can flip. A row 5 or 6 is quoted with its game-bar columns.",
    "Stage 3 trigger (§5): a one-at-a-time level triggers if its reading differs from its arm's centre's (A6), or "
    "if at either member of the centre's extended pair, in either layer, its median false-match or miss lies "
    "outside the centre's 10th-90th seed range at that threshold (owner, 2026-11-26, no effect-size floor). "
    "triggers.json records each arm's pair and whether it is a bound: A-world's is the grid's floor, where every "
    "threshold fails.",
    "Paired comparisons: cross cells of one arm that differ only in one crossed factor. Each pair reports both "
    "readings and the change in L-shipped's score at its own extended pair (the worse of median false-match and "
    "median miss over both members).",
    "A-world cells with a running centroid are Maxim's unmeasured configuration for the world channel "
    "(ECConfig.frozen_centroid_modalities ships world frozen; Maxim 0dd412e4, src/maxim/similarity/ec.py); they "
    "don't describe the channel as shipped.",
)


def _num(text: str) -> float:
    return float("nan") if text == "" else float(text)


def _level(text: str) -> tuple[int, float | str]:
    """Sort key for a factor level: numbers by value, then words."""
    try:
        return (0, float(text))
    except ValueError:
        return (1, text)


@dataclass(frozen=True)
class Layer:
    sel: dict[str, tuple[float, float]]
    bars: dict[str, dict[str, bool]]
    rates: dict[float, dict[str, str]]
    gate_rate: float

    def rate(self, t: float, key: str) -> float:
        return _num(self.rates[t][key])

    def score(self, selection: str) -> float:
        lo, hi = self.sel[selection]
        return max(max(self.rate(t, "false_match_med"), self.rate(t, "miss_med")) for t in (lo, hi))

    def meets(self, selection: str) -> bool:
        return self.bars[selection]["meets_band"]


@dataclass(frozen=True)
class CellResult:
    index: int
    kind: str
    settings: dict[str, str]
    ideal: Layer
    shipped: Layer


def _layer(rows: list[dict[str, str]]) -> Layer:
    first = rows[0]
    sel = {}
    for name in SELECTIONS:
        if first.get(f"sel_{name}"):
            lo, hi = (float(x) for x in first[f"sel_{name}"].split("/"))
            sel[name] = (lo, hi)
    bars = {name: {b: first[f"{b}_{name}"] == "True" for b in BARS} for name in sel}
    rates: dict[float, dict[str, str]] = {}
    for r in rows:
        t = float(r["threshold"])
        rate_cols = {k: v for k, v in r.items() if k.endswith(("_med", "_p10", "_p90"))}
        if t in rates and rates[t] != rate_cols:
            raise SystemExit(f"read_stage2: threshold {t} repeats with different rates")
        rates.setdefault(t, rate_cols)
    return Layer(sel=sel, bars=bars, rates=rates, gate_rate=_num(first["gate_rate"]))


def load_cell(path: Path, entry: dict) -> CellResult:
    """A cell file, refused unless it is complete and holds the cell its listing entry names."""
    rows = cellfile.read_cell(path)
    settings, kind = cellfile.settings_of(rows), rows["ideal"][0]["kind"]
    if kind != entry["kind"] or settings != entry["settings"]:
        diff = {k: (settings[k], entry["settings"][k]) for k in SETTINGS if settings[k] != entry["settings"][k]}
        raise SystemExit(f"read_stage2: {path.name} doesn't hold listed cell {entry['index']} ({kind}, {diff})")
    return CellResult(entry["index"], kind, settings, _layer(rows["ideal"]), _layer(rows["shipped"]))


def load_cells(out: Path, *, partial: bool) -> tuple[list[CellResult], list[int]]:
    """Every listed cell with a file, and the listed cells without one (refused unless partial)."""
    listing = cellfile.read_listing(out / "stage2_cells.json")
    files, missing = cellfile.planned_files(out / "cells", listing)
    if missing and not partial:
        raise SystemExit(f"read_stage2: listed cells without a file: {missing}; --partial reads the rest")
    cells = [load_cell(files[e["index"]], e) for e in listing["cells"] if e["index"] in files]
    grids = {tuple(c.shipped.rates) for c in cells}
    if len(grids) > 1:
        raise SystemExit("read_stage2: cells were run on different shipped grids")
    return cells, missing


def code_versions(out: Path) -> dict[int, str]:
    """Each run cell's code version from its timing lines; every distinct version is listed, none dropped."""
    seen: dict[int, list[str]] = defaultdict(list)
    with (out / "timing.jsonl").open() as f:
        for line in f:
            t = json.loads(line)
            code = t.get("code")
            text = (
                "unrecorded (see provenance.txt)"
                if code is None
                else ",".join(f"{k}:{v[:12]}" for k, v in sorted(code.items()))
            )
            if text not in seen[t["index"]]:
                seen[t["index"]].append(text)
    return {i: " | ".join(v) if len(v) == 1 else "MIXED: " + " | ".join(v) for i, v in seen.items()}


def load_stage1(path: Path) -> dict[tuple[str, ...], dict[str, str]]:
    """Stage 1's offline reading per condition: its fine and protocol rows, and whether they differ."""
    out: dict[tuple[str, ...], dict[str, str]] = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["kind"] == "main":
                mine = {"row_fine": r["row_fine"], "row_protocol": r["row_protocol"], "row_flip": r["row_flip"]}
                if out.setdefault(tuple(r[k] for k in STAGE1_KEY), mine) != mine:
                    raise SystemExit(f"read_stage2: Stage 1 reads condition {[r[k] for k in STAGE1_KEY]} two ways")
    return out


def check_controls(out: Path) -> list[str]:
    """Every failed control, by name; an empty list means the run stands."""
    failed = []
    positive = json.loads((out / "control_positive.json").read_text())["check_at_centre_pairs"]
    failed += [f"positive {k}" for k, v in positive.items() if not v["passes"]]
    floor = json.loads((out / "control_floor.json").read_text())
    failed += [f"floor {k}" for k, v in floor.items() if not v["passes"]]
    return failed


def row_of(cell: CellResult, stage1_row: str) -> str:
    """The §7 row: the first that holds (§10's rulings say which selection each row reads)."""
    if stage1_row in ("1", "2"):
        return stage1_row
    if not cell.ideal.meets("fine"):
        return "3"
    if not cell.shipped.meets("extended"):
        return "4"
    return "6" if cell.shipped.meets("at_0.85") else "5"


def flags_of(cell: CellResult, row: str) -> dict[str, bool]:
    shipped_ext = cell.shipped.meets("extended")
    return {
        "row7_example": row == "3" and shipped_ext,
        "ideal_fine_only": row in ("4", "5", "6") and not cell.ideal.meets("extended"),
        "shipped_0.85_only": row == "4" and cell.shipped.meets("at_0.85"),
        "world_row3_unattributed": row == "3" and cell.settings["arm"] == "world",
    }


def _bound(pair: tuple[float, float]) -> str:
    return "top" if pair[1] >= TOP else ("bottom" if pair[0] <= BOTTOM else "")


def _gained(cell: CellResult) -> bool:
    gain_on = cell.settings["gain_on"]
    return cell.settings["arm"] == "world" if gain_on == "" else gain_on == "True"


def _at_085(layer: Layer) -> dict[str, object]:
    """The worse rate over the fixed 0.85 pair, and whether the band lies inside its seed range."""
    worst = max(
        ((layer.rate(t, f"{k}_med"), t, k) for t in layer.sel["at_0.85"] for k in ("false_match", "miss")),
        key=lambda x: x[0],
    )
    value, t, key = worst
    lo, hi = layer.rate(t, f"{key}_p10"), layer.rate(t, f"{key}_p90")
    return {
        "shipped_0.85_worst": value, "shipped_0.85_worst_is": f"{key}@{t}",
        "shipped_0.85_band_in_seed_range": lo <= BAND <= hi,
    }  # fmt: skip


def _selections_out(cell: CellResult) -> dict[str, object]:
    out: dict[str, object] = {}
    for name, layer in (("ideal", cell.ideal), ("shipped", cell.shipped)):
        for sel in ("extended", "fine", "at_0.85"):
            if sel in layer.sel:
                out[f"{name}_{sel}"] = "/".join(map(str, layer.sel[sel]))
                out |= {f"{name}_{sel}_{b}": layer.bars[sel][b] for b in BARS}
        out[f"{name}_bound"] = _bound(layer.sel["extended"])
    return out


def reading_row(cell: CellResult, stage1: dict[tuple[str, ...], dict[str, str]]) -> dict[str, object]:
    s1 = stage1[tuple(cell.settings[k] for k in CONDITION)]
    row = row_of(cell, s1["row_fine"])
    read_at = "at_0.85" if row == "6" else "extended"
    out: dict[str, object] = {"index": cell.index, "kind": cell.kind, **cell.settings}
    out |= {"stage1_row": s1["row_fine"], "stage1_row_protocol": s1["row_protocol"]}
    out["stage1_row_flip"] = s1["row_flip"]
    out |= {"reading": row, "read_at": read_at, **flags_of(cell, row), **_selections_out(cell)}
    out |= {"shipped_gate_rate": cell.shipped.gate_rate, **_at_085(cell.shipped)}
    lo, hi = cell.shipped.sel[read_at]
    operating = row in ("5", "6") and not _bound(cell.shipped.sel["extended"])  # a pair that meets, not a bound
    out["gained_pair_above_0.85"] = operating and _gained(cell) and lo > 0.85
    out["gained_pair_below_0.85"] = operating and _gained(cell) and hi < 0.85
    return out


def _outside(cell: CellResult, centre: CellResult) -> list[str]:
    hits = []
    for name in ("ideal", "shipped"):
        mine, base = getattr(cell, name), getattr(centre, name)
        for t in base.sel["extended"]:
            for key in ("false_match", "miss"):
                v = mine.rate(t, f"{key}_med")
                lo, hi = base.rate(t, f"{key}_p10"), base.rate(t, f"{key}_p90")
                if math.isnan(v) or not lo <= v <= hi:
                    hits.append(f"{name}:{t}:{key}={v} vs [{lo}, {hi}]")
    return hits


def centres_of(cells: list[CellResult]) -> dict[str, CellResult]:
    """Each arm's centre, refused unless there is exactly one."""
    out = {}
    for arm, kind in CENTRES.items():
        found = [c for c in cells if c.kind == kind and c.settings["arm"] == arm]
        if len(found) != 1:
            raise SystemExit(f"read_stage2: {len(found)} cells of kind {kind}; the trigger needs exactly one")
        out[arm] = found[0]
    return out


def one_at_a_time(cells: list[CellResult], rows: dict[int, dict[str, object]]) -> list[dict[str, object]]:
    """Each one-at-a-time level against its arm's centre."""
    centres, out, seen = centres_of(cells), [], set()
    for cell in (c for c in cells if c.kind.startswith("oat:")):
        arm = cell.settings["arm"]
        if (arm, cell.kind) in seen:
            raise SystemExit(f"read_stage2: two {arm} cells of kind {cell.kind}")
        seen.add((arm, cell.kind))
        factor, value = cell.kind[4:].split("=", 1)
        reading, centre_reading = rows[cell.index]["reading"], rows[centres[arm].index]["reading"]
        outside = _outside(cell, centres[arm])
        out.append({
            "arm": arm, "factor": factor, "value": value, "kind": cell.kind, "reading": reading,
            "centre_reading": centre_reading, "reading_changed": reading != centre_reading,
            "outside_centre_range": outside, "triggers": reading != centre_reading or bool(outside),
        })  # fmt: skip
    return out


def paired(cells: list[CellResult], rows: dict[int, dict[str, object]]) -> dict[str, dict[str, object]]:
    """Per arm and crossed factor, the cross cells that differ only in that factor."""
    out: dict[str, dict[str, object]] = {}
    for arm in CENTRES:
        mine = [c for c in cells if c.settings["arm"] == arm]
        for factor in CROSSED:
            groups: dict[tuple[str, ...], list[CellResult]] = defaultdict(list)
            for c in mine:
                groups[tuple(c.settings[k] for k in SETTINGS if k != factor)].append(c)
            if any(len(g) > 2 for g in groups.values()):
                raise SystemExit(f"read_stage2: more than two {arm} cross cells differ only in {factor}")
            pairs = [sorted(g, key=lambda c: _level(c.settings[factor])) for g in groups.values() if len(g) == 2]
            changes = Counter(f"{rows[a.index]['reading']}->{rows[b.index]['reading']}" for a, b in pairs)
            deltas = [b.shipped.score("extended") - a.shipped.score("extended") for a, b in pairs]
            out[f"{arm}:{factor}"] = {
                "levels": sorted({c.settings[factor] for c in mine}, key=_level), "pairs": len(pairs),
                "readings_first_to_second": dict(sorted(changes.items())),
                "shipped_score_delta_median": statistics.median(deltas) if deltas else None,
            }  # fmt: skip
    return out


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval="")
        w.writeheader()
        w.writerows(rows)


def readings_summary(rows: list[dict[str, object]]) -> dict[str, int]:
    """Readings counted with row 7's examples and the ideal_fine_only cells apart from their plain rows."""

    def label(r: dict[str, object]) -> str:
        mark = " (row7_example)" if r["row7_example"] else (" (ideal_fine_only)" if r["ideal_fine_only"] else "")
        return f"{r['reading']}{mark}"

    labels = (label(r) for r in rows)
    return dict(sorted(Counter(labels).items()))


def _triggers(oat: list[dict[str, object]], centres: dict[str, CellResult], cells: int, missing: list[int]) -> dict:
    read_at = {arm: {"pair": list(c.shipped.sel["extended"]), "bound": _bound(c.shipped.sel["extended"])}
               for arm, c in centres.items()}  # fmt: skip
    triggered = [{"arm": t["arm"], "factor": t["factor"], "value": t["value"]} for t in oat if t["triggers"]]
    return {"cells_read": cells, "missing": missing, "partial": bool(missing), "centre_pairs": read_at,
            "triggered": triggered}  # fmt: skip


def _summary(rows: list[dict[str, object]], oat: list[dict[str, object]]) -> None:
    for arm in CENTRES:
        mine = [r for r in rows if r["arm"] == arm and r["kind"] == "cross"]
        print(f"read_stage2: {arm} cross readings", readings_summary(mine))
    for flag in ("row7_example", "ideal_fine_only", "shipped_0.85_only"):
        print(f"read_stage2: {flag} cells", [r["index"] for r in rows if r[flag]])
    print("read_stage2: triggered", [(t["arm"], t["factor"], t["value"]) for t in oat if t["triggers"]])


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    for name in ("stage2_out", "stage1_csv", "dest"):
        ap.add_argument(name)
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args(argv)
    out, dest = Path(args.stage2_out), Path(args.dest)
    failed = check_controls(out)
    if failed:
        print("read_stage2: VOID, a control failed:", failed)
        return 1
    cells, missing = load_cells(out, partial=args.partial)
    stage1 = load_stage1(Path(args.stage1_csv))
    rows = [reading_row(c, stage1) for c in cells]
    versions = code_versions(out)
    for c, r in zip(cells, rows, strict=True):
        r["code"] = versions.get(c.index, "no timing line")
    by_index = {c.index: r for c, r in zip(cells, rows, strict=True)}
    oat = one_at_a_time(cells, by_index)
    cross = [c for c in cells if c.kind == "cross"]
    comparisons = {"notes": NOTES, "missing": missing, "one_at_a_time": oat, "paired": paired(cross, by_index)}
    dest.mkdir(parents=True, exist_ok=True)
    write_csv(dest / "reading.csv", rows)
    (dest / "comparisons.json").write_text(json.dumps(comparisons, indent=1))
    triggers = {"version": 1, "listing_sha256": hashlib.sha256((out / "stage2_cells.json").read_bytes()).hexdigest()}
    triggers |= _triggers(oat, centres_of(cells), len(cells), missing)
    (dest / "triggers.json").write_text(json.dumps(triggers, indent=1))
    _summary(rows, oat)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
