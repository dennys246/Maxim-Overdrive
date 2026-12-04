"""Stage 1's A3 runs under stage 1b's rule 1 (O106): what precision and cost stage 1 would have scored, re-derived
with stage 1b's checks. A one-off tool, not part of the instrument; its output is ``evidence/rule1_stage1.json``.

- Cost: model calls per C1 candidate, over every dev sample of the run (150 prompts x 8 seeds), with stage 1b's
  bootstrap upper bound at 98.75%.
- Precision: the owner's "yes" among the C1 candidates of stage 1's labelled paired set (its A3 M1 passes on the dev
  pool, two seeds), with the exact lower bound at 98.75%. The two are over different samples: precision needs labels,
  which only the paired set has.

    python -m specgen1b.measure_rule1 --out specgen1b/evidence/rule1_stage1.json   # from spikes/
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import outcomes, stats
from specgen1b.instrument import load_instrument
from specgen1b.strict import read_jsonl

LABELLING = protocol.HERE / "labelling"


def _c1_candidate(rec: dict[str, Any], meta: dict[str, Any], inst: Any, arms_yaml: Any) -> bool:
    verdict, spec, faults, _ = outcomes._a3_outcome(rec, inst, arms_yaml)  # noqa: SLF001 - the scorer's own reading
    return bool(verdict.m1_pass and not outcomes._degenerate(spec, meta) and not faults)  # noqa: SLF001


def measure(model: str) -> dict[str, Any]:
    inst, arms_yaml = load_instrument(), protocol.load_arms()
    meta = {p["id"]: p for p in protocol.load_prompts("dev")}
    rows = read_jsonl(protocol.HERE / "runs" / f"{model}-A3-dev.jsonl")[1:]
    cand = {(r["prompt_id"], r["seed"]): _c1_candidate(r, meta[r["prompt_id"]], inst, arms_yaml) for r in rows}
    per_prompt: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for r in rows:
        per_prompt[r["prompt_id"]][0] += len(r["attempts"])
        per_prompt[r["prompt_id"]][1] += cand[(r["prompt_id"], r["seed"])]
    lvl = stats.level(len(inst.rule["rule1_arms"]))
    cost = stats.calls_per({k: (v[0], v[1]) for k, v in per_prompt.items()}, f"stage1/cost/{model}", lvl, inst)
    labels = {r["id"]: r["label"] for r in read_jsonl(LABELLING / "labels.jsonl")}
    key = read_jsonl(LABELLING / "key" / "key.jsonl")
    yes: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for k in key:
        drawn = k["set"] == "paired" and k["model"] == model and k["arm"] == "A3" and k["m1_pass"]
        if drawn and k["id"] in labels and cand[(k["prompt_id"], k["seed"])]:
            yes[k["prompt_id"]][0] += labels[k["id"]] == "yes"
            yes[k["prompt_id"]][1] += 1
    precision = stats.precision({k: (v[0], v[1]) for k, v in yes.items()}, lvl)
    samples = len(rows)
    return {"samples": samples, "c1_candidates": sum(cand.values()), "calls": sum(len(r["attempts"]) for r in rows),
            "cost_calls_per_delivered": cost, "precision_paired_set": precision}  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    result = {"what": "stage 1's A3 runs under stage 1b's rule 1 (O106)", **{m: measure(m) for m in ("R", "S")}}
    Path(args.out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
