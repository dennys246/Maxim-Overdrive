"""Read Stage 2 of the person re-identification probe against protocol §7, and evaluate §5's Stage 3 trigger.

Protocol: docs/design/research/person_reid_probe/protocol.md (frozen at c9b3070, amendments in §10). Standard
library only, so any Python runs it:

    python3 -I spikes/person_reid_probe/read_stage2.py <stage2-out> <stage1_selected.csv> <dest>

It refuses to read anything if a control failed (§6: the run is void). It writes, under <dest>:
- reading.csv: one row per cell with its §7 row, the selections and bars it was read on, and flags;
- comparisons.json: every Stage 2 comparison §5 says is reported (one at a time against the arm's centre, and
  each crossed factor as paired cells);
- triggers.json: the factor levels §5's rule triggers, which stage3.py takes as input.
"""

from __future__ import annotations

import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

STAGE1_KEY = ("n_features", "ranges", "sigma_w", "twins", "stress", "names")
CONDITION = ("n", "ranges", "sigma_w", "twins", "stress", "names")  # the same key, in Stage 2's names
SETTINGS = (
    "arm", "n", "ranges", "sigma_w", "p", "stress", "twins", "names",
    "centroid", "min_delta", "units", "e", "place", "identity", "gain_on",
)  # fmt: skip
CROSSED = ("centroid", "min_delta", "units", "ranges", "sigma_w", "p", "arm")
BARS = ("meets_band", "meets_well", "game_bar")
SELECTIONS = ("protocol", "extended", "at_0.85")
CENTRES = {"person": "centre", "world": "centre:world"}
TOP, BOTTOM = 0.999, 0.70  # the extended grid's ends

NOTES = (
    "Rows 1 and 2 come from Stage 1's fine reading of the same condition (N, ranges, sigma_w, twins, stress, name "
    "set; Stage 1 has no P). A-world's rows 1 and 2 are those of its person features; Stage 1 has no environment.",
    "Rows 3 and 4 compare both layers on the extended selection (A4: like with like). Row 5 is L-shipped meeting "
    "the band at its extended pair but not at the fixed 0.85 pair; row 6 is meeting it at the fixed 0.85 pair "
    "(§3). The first row that holds is the reading (§7). Read that way, row 7 is unreachable: an ideal failure is "
    "row 3 whatever L-shipped does. Cells where L-shipped meets and L-online-ideal doesn't (row 7's own example) "
    "are flagged row7_example, and the reading keeps the literal row.",
    "A pair at an end of the extended grid (0.998/0.999, or 0.70/0.75) is a bound: a threshold past it might do "
    "better. It is flagged per layer.",
    "maxim_a5 marks a gained cell read at a pair other than the fixed 0.85 one (§5's A5: gain with a moved "
    "threshold contradicts Maxim's recorded finding). Every A-world row away from 0.85 is one.",
    "Stage 3 trigger (§5): a one-at-a-time level triggers if its reading differs from its arm's centre's (kind "
    "'centre' for A-person, 'centre:world' for A-world, A6), or if at either member of the centre's extended "
    "pair, in either layer, its median false-match or miss lies outside the centre's 10th-90th seed range at "
    "that threshold. Both layers and both members are an interpretation of 'the centre's held-out threshold'.",
    "Paired comparisons: cross cells that differ only in one crossed factor. Each pair reports both readings "
    "and the change in L-shipped's score at its own extended pair (the worse of median false-match and median "
    "miss over both members, the selection's own score).",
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


def load_cell(path: Path) -> CellResult:
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    by_layer = {lay: [r for r in rows if r["layer"] == lay] for lay in ("ideal", "shipped")}
    first = by_layer["ideal"][0]
    return CellResult(
        index=int(path.name[:3]),
        kind=first["kind"],
        settings={k: first[k] for k in SETTINGS},
        ideal=_layer(by_layer["ideal"]),
        shipped=_layer(by_layer["shipped"]),
    )


def load_stage1(path: Path) -> dict[tuple[str, ...], str]:
    out: dict[tuple[str, ...], str] = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["kind"] == "main":
                out.setdefault(tuple(r[k] for k in STAGE1_KEY), r["row_fine"])
    return out


def check_controls(out: Path) -> list[str]:
    """Every failed control, by name; an empty list means the run stands."""
    failed = []
    positive = json.loads((out / "control_positive.json").read_text())["check_at_centre_pairs"]
    failed += [f"positive {k}" for k, v in positive.items() if not v["passes"]]
    floor = json.loads((out / "control_floor.json").read_text())
    failed += [f"floor {k}" for k, v in floor.items() if not v["passes"]]
    return failed


def row_of(cell: CellResult, stage1_row: str) -> tuple[str, bool]:
    """The §7 row (first that holds) and whether the cell is row 7's own example."""
    if stage1_row in ("1", "2"):
        return stage1_row, False
    ideal = cell.ideal.bars["extended"]["meets_band"]
    shipped = cell.shipped.bars["extended"]["meets_band"]
    if not ideal:
        return "3", shipped
    if not shipped:
        return "4", False
    return ("6" if cell.shipped.bars["at_0.85"]["meets_band"] else "5"), False


def _bound(pair: tuple[float, float]) -> str:
    return "top" if pair[1] >= TOP else ("bottom" if pair[0] <= BOTTOM else "")


def _gained(cell: CellResult) -> bool:
    gain_on = cell.settings["gain_on"]
    return cell.settings["arm"] == "world" if gain_on == "" else gain_on == "True"


def reading_row(cell: CellResult, stage1: dict[tuple[str, ...], str]) -> dict[str, object]:
    s1 = stage1[tuple(cell.settings[k] for k in CONDITION)]
    row, example7 = row_of(cell, s1)
    read_at = "at_0.85" if row == "6" else "extended"
    out: dict[str, object] = {"index": cell.index, "kind": cell.kind, **cell.settings, "stage1_row": s1}
    out |= {"reading": row, "row7_example": example7, "read_at": read_at}
    for name, layer in (("ideal", cell.ideal), ("shipped", cell.shipped)):
        for sel in ("extended", "at_0.85"):
            if sel in layer.sel:
                out[f"{name}_{sel}"] = "/".join(map(str, layer.sel[sel]))
                out |= {f"{name}_{sel}_{b}": layer.bars[sel][b] for b in BARS}
        out[f"{name}_bound"] = _bound(layer.sel["extended"])
    out["shipped_gate_rate"] = cell.shipped.gate_rate
    out["maxim_a5"] = _gained(cell) and row in ("3", "4", "5")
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


def one_at_a_time(
    cells: dict[tuple[str, str], CellResult], rows: dict[tuple[str, str], dict[str, object]]
) -> list[dict[str, object]]:
    """Each one-at-a-time level against its arm's centre; cells and rows are keyed by (arm, kind)."""
    out = []
    for (arm, kind), cell in cells.items():
        if not kind.startswith("oat:"):
            continue
        factor, value = kind[4:].split("=", 1)
        centre = (arm, CENTRES[arm])
        if centre not in cells:
            continue
        outside = _outside(cell, cells[centre])
        changed = rows[(arm, kind)]["reading"] != rows[centre]["reading"]
        out.append({
            "arm": arm, "factor": factor, "value": value, "kind": kind,
            "reading": rows[(arm, kind)]["reading"], "centre_reading": rows[centre]["reading"],
            "reading_changed": changed, "outside_centre_range": outside, "triggers": changed or bool(outside),
        })  # fmt: skip
    return out


def paired(cells: list[CellResult], rows: dict[int, dict[str, object]]) -> dict[str, dict[str, object]]:
    out = {}
    for factor in CROSSED:
        groups: dict[tuple[str, ...], list[CellResult]] = defaultdict(list)
        for c in cells:
            groups[tuple(c.settings[k] for k in SETTINGS if k != factor)].append(c)
        pairs = [sorted(g, key=lambda c: _level(c.settings[factor])) for g in groups.values() if len(g) == 2]
        changes = Counter(f"{rows[a.index]['reading']}->{rows[b.index]['reading']}" for a, b in pairs)
        deltas = [b.shipped.score("extended") - a.shipped.score("extended") for a, b in pairs]
        levels = sorted({c.settings[factor] for c in cells}, key=_level)
        out[factor] = {
            "levels": levels, "pairs": len(pairs), "readings_first_to_second": dict(changes),
            "shipped_score_delta_median": statistics.median(deltas) if deltas else None,
        }  # fmt: skip
    return out


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval="")
        w.writeheader()
        w.writerows(rows)


def _summary(rows: list[dict[str, object]], oat: list[dict[str, object]]) -> None:
    for arm in ("person", "world"):
        mine = [r for r in rows if r["arm"] == arm and r["kind"] == "cross"]
        print(f"read_stage2: {arm} cross readings", dict(sorted(Counter(r["reading"] for r in mine).items())))
    print("read_stage2: row7_example cells", [r["index"] for r in rows if r["row7_example"]])
    print("read_stage2: bounds", [(r["index"], r["ideal_bound"], r["shipped_bound"]) for r in rows
                                  if r["ideal_bound"] or r["shipped_bound"]])  # fmt: skip
    print("read_stage2: triggered", [(t["arm"], t["factor"], t["value"]) for t in oat if t["triggers"]])


def main(argv: list[str]) -> int:
    out, stage1_csv, dest = (Path(a) for a in argv)
    failed = check_controls(out)
    if failed:
        print("read_stage2: VOID, a control failed:", failed)
        return 1
    stage1 = load_stage1(stage1_csv)
    cells = [load_cell(p) for p in sorted((out / "cells").glob("*.csv"))]
    rows = [reading_row(c, stage1) for c in cells]
    # Only the centres and the one-at-a-time cells are looked up by kind; the three as-shipped cells share one.
    keyed = {*CENTRES.values()}
    by_kind = {(c.settings["arm"], c.kind): c for c in cells if c.kind in keyed or c.kind.startswith("oat:")}
    rows_by_kind = {
        (str(r["arm"]), str(r["kind"])): r for r in rows if r["kind"] in keyed or str(r["kind"]).startswith("oat:")
    }
    if len(by_kind) != sum(c.kind in keyed or c.kind.startswith("oat:") for c in cells):
        raise SystemExit("read_stage2: two cells share an arm and a kind")
    oat = one_at_a_time(by_kind, rows_by_kind)
    cross = [c for c in cells if c.kind == "cross"]
    comparisons = {"notes": NOTES, "one_at_a_time": oat, "paired": paired(cross, {r["index"]: r for r in rows})}
    dest.mkdir(parents=True, exist_ok=True)
    _write_csv(dest / "reading.csv", rows)
    (dest / "comparisons.json").write_text(json.dumps(comparisons, indent=1))
    triggered = [{"arm": t["arm"], "factor": t["factor"], "value": t["value"]} for t in oat if t["triggers"]]
    (dest / "triggers.json").write_text(json.dumps({"cells_read": len(cells), "triggered": triggered}, indent=1))
    _summary(rows, oat)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
