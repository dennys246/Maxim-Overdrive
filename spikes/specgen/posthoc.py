"""Two analyses of stage 1 that the plan did not pre-register (results.md, "Post-hoc"). Throwaway spike code.

``boxes``: why A3's final replies are refused ``out_of_range``, by the shape of their boxes. It reads the codes
generation recorded (``397e8db``); ``score.py`` re-derived the same breakdown on its engine. ``slack``: §6's best
case, and how many of R-A3's paired samples could be labelled other than "yes" before rule 2 fails. Neither decides
anything; §6 decides on the owner's labels. Run from ``spikes/specgen/``:

    python posthoc.py boxes --runs runs
    python posthoc.py slack --runs runs
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import labelling
import numpy as np
import protocol
import score

DRAWS, MAX_K = 200, 6


def box_faults(spec: dict[str, Any]) -> tuple[set[str], int, int]:
    """The fault kinds of a reply's boxes, its inverted axes, and how many of those have max at most half of min."""
    kinds: set[str] = set()
    inverted = sizeish = 0
    for p in spec.get("primitives", []):
        if p.get("kind") != "box":
            continue
        for lo, hi in zip(p["min_cm"], p["max_cm"], strict=True):
            if hi < lo:
                kinds.add("max below min")
                inverted += 1
                sizeish += hi <= lo / 2
            elif hi == lo:
                kinds.add("zero extent")
    return kinds, inverted, sizeish


def boxes(runs: Path, model: str) -> dict[str, Any]:
    """A3 dev: the final attempt's out_of_range causes, attempts used, and what the retries fixed."""
    rows = [json.loads(line) for line in (runs / f"{model}-A3-dev.jsonl").read_text().splitlines()[1:]]
    causes: Counter[str] = Counter()
    inverted = sizeish = 0
    for r in rows:
        last = r["attempts"][-1]
        if last.get("code") == "out_of_range":
            kinds, inv, half = box_faults(json.loads(last["raw"]))
            causes[" + ".join(sorted(kinds)) or "not a box"] += 1
            inverted, sizeish = inverted + inv, sizeish + half
    first = [r for r in rows if r["attempts"][0].get("code") == "out_of_range"]
    return {
        "samples": len(rows),
        "final_out_of_range": dict(causes.most_common()),
        "inverted_axes": inverted,
        "inverted_max_at_most_half_min": sizeish,
        "attempts_used": dict(sorted(Counter(len(r["attempts"]) for r in rows).items())),
        "first_attempt_out_of_range": len(first),
        "fixed_by_retries": dict(
            Counter(
                str(r["attempts"][-1].get("code") or r["attempts"][-1].get("klass"))
                for r in first
                if r["attempts"][-1].get("m1_pass")
            )
        ),
        "first_out_of_range_ends_as": dict(
            Counter(str(r["attempts"][-1].get("code") or r["attempts"][-1].get("klass")) for r in first)
        ),
    }


def all_yes(draws: labelling.Draws) -> score.Labels:
    """Every paired S-A3 and R-A3 sample labelled "yes": §6's best case, built from the samples, so no labelling key
    or sheet is read and the owner's blinding is untouched."""
    keys = [(m, "A3", p, seed) for m in ("S", "R") for p in draws.paired for seed in labelling.PAIRED_SEEDS]
    return score.Labels(dict.fromkeys(keys, "yes"), dict.fromkeys(keys, "paired"))


def _rule_2(samples: list[score.Sample], draws: labelling.Draws, base: score.Labels, off: tuple[Any, ...]) -> bool:
    labels = score.Labels(dict(base.label) | dict.fromkeys(off, "no"), base.sets)
    return bool(score.decision(samples, draws, labels)["rule"] == 2)


def slack(runs: Path) -> dict[str, Any]:
    """§6 with every paired render "yes" (k = 0), and how often rule 2 still holds with k of R-A3's good-if-yes
    paired samples relabelled "no": exact over every choice for k = 1 and 2, and over 200 draws for k = 3 to 6, each
    k with its own generator (errata E10's rule). S's labels can't change rule 2: lowering L only widens Δ. Only
    counts are reported, never which samples, so the result can't steer the owner's labels."""
    samples = score.load([runs / "S-A3-dev.jsonl", runs / "R-A3-dev.jsonl"], protocol.load_arms(), "dev")
    draws = labelling.draw(np.random.default_rng(score.SEED), protocol.load_prompts("dev"))
    base = all_yes(draws)
    index = {s.key: s for s in samples}
    cand = sorted(k for k in base.label if k[0] == "R" and score.is_good(index[k], "yes"))
    out: dict[str, Any] = {"best_case": score.decision(samples, draws, base), "good_if_yes": len(cand)}
    held: dict[int, dict[str, Any]] = {}
    for k in (1, 2):
        hits = [_rule_2(samples, draws, base, c) for c in itertools.combinations(cand, k)]
        held[k] = {"exact": True, "holds": sum(hits), "of": len(hits), "share": sum(hits) / len(hits)}
    for k in range(3, MAX_K + 1):
        rng = np.random.default_rng([score.SEED, k])
        hits = [
            _rule_2(samples, draws, base, tuple(cand[i] for i in rng.choice(len(cand), k, replace=False)))
            for _ in range(DRAWS)
        ]
        held[k] = {"exact": False, "holds": sum(hits), "of": DRAWS, "share": sum(hits) / DRAWS}
    out["rule_2_holds"] = held
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("boxes", "slack"))
    ap.add_argument("--runs", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.what == "boxes":
        out: dict[str, Any] = {m: boxes(a.runs, m) for m in ("S", "R")}
    else:
        out = slack(a.runs)
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
