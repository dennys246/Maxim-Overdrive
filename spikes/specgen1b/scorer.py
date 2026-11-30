"""Score stage 1b's runs (brief §5, §8; plan §4, §5, §6). Throwaway spike code, never imported by ``src/``.

Every verdict is re-derived from the raw replies (``outcomes.py``). Per (model, arm) it reports M1, S1 (M1 passes with
no step 5 fault, ``too_small`` included), S2 (each code at the scored attempt, steps 2 to 5), S3 (the diagnostics),
the attempts used, the C0 and C1 candidate rates, and the iteration's objective, the mean C1 candidate rate over the
four B arms. With labels it adds C0 and C1 (brief §5), and at the final test plan §6's rule per model:
1. any B arm whose C1 lower bound, at 98.75% two-sided, reaches P becomes the Phase 6 caller candidate;
2. each hypothesis on its pair (H1: B1 - B0, H2: B2 - B1, both on C1; H3: B3 - B2 on M1), at 98.33%: a paired Δ that
   excludes zero with the later arm higher is adopted into the generator's loop;
3. otherwise, neither.
C2 and the A3 rerun are reported beside the rule and never in it (O58; brief §6).

    python -m specgen1b.scorer --runs <run files> --out <json> [--test-prompts <file>]
        [--labels-dir <set dir> --labels <labels.jsonl>] [--draw iteration:<k> | --draw test [--cut-s]] [--check]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import freeze, labels, labelsets, outcomes, prompts, stats
from specgen1b.arms import B_ARMS
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.labels import Label
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey, read_run
from specgen1b.strict import FileRefused

Cell = tuple[str, str]  # (model, arm)


def load(
    paths: Iterable[Path], meta: Mapping[str, Mapping[str, Any]], inst: Instrument, frozen: Mapping[str, Any]
) -> list[Outcome]:
    """Every sample of every run, re-derived; refused unless each run's frozen files are this tree's."""
    arms_yaml, packs, out = protocol.load_arms(), outcomes.packs_by_hash(inst), {}
    for path in paths:
        head, samples = read_run(path)
        if head["frozen"] != frozen:
            raise FileRefused(f"{path.name} was run on other frozen files than this tree's")
        for rec in samples:
            o = outcomes.outcome(rec, head, meta[rec["key"]["prompt_id"]], packs=packs, inst=inst, arms_yaml=arms_yaml)
            if o.key in out:
                raise FileRefused(f"{o.key} appears in two run files")
            out[o.key] = o
    return [out[k] for k in sorted(out)]


def _cells(outs: Sequence[Outcome]) -> dict[Cell, list[Outcome]]:
    cells: dict[Cell, list[Outcome]] = defaultdict(list)
    for o in outs:
        cells[(o.key.model, o.key.arm)].append(o)
    return dict(sorted(cells.items()))


def _per_prompt(outs: Iterable[Outcome], value: Any) -> dict[str, tuple[float, float]]:
    """(Σ value, count) per prompt, skipping samples whose value is None."""
    acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for o in outs:
        v = value(o)
        if v is not None:
            acc[o.key.prompt_id][0] += float(v)
            acc[o.key.prompt_id][1] += 1.0
    return {k: (v[0], v[1]) for k, v in acc.items()}


def _rate(outs: Iterable[Outcome], value: Any, name: str, inst: Instrument, comparisons: int = 1) -> dict[str, Any]:
    return stats.rate(_per_prompt(outs, value), name, stats.level(comparisons), inst.sizes["resamples"])


def cell_metrics(cell: Cell, outs: Sequence[Outcome], inst: Instrument) -> dict[str, Any]:
    name = "/".join(cell)
    passing = [o for o in outs if o.m1_pass]
    diag = [o for o in passing if o.components is not None]
    return {
        "samples": len(outs),
        "m1": _rate(outs, lambda o: o.m1_pass, f"m1/{name}", inst),
        "s1_rules_pass": _rate(passing, lambda o: o.step5_faults == 0, f"s1/{name}", inst),
        "s2_fault_mix": dict(sorted(Counter(f.code for o in outs for f in o.faults).items())),
        "s3_more_than_one_component": sum(o.components is not None and o.components > 1 for o in diag) / len(diag)
        if diag
        else None,
        "s3_com_off_base": sum(o.com_over_base is False for o in diag) / len(diag) if diag else None,
        "c0_candidate": _rate(outs, lambda o: o.c0_candidate, f"c0cand/{name}", inst),
        "c1_candidate": _rate(outs, lambda o: o.c1_candidate, f"c1cand/{name}", inst),
        "attempts_mean": sum(o.attempts for o in outs) / len(outs),
        "classes": dict(sorted(Counter(o.klass if o.code is None else f"{o.klass}:{o.code}" for o in outs).items())),
        "scored_disagrees": sum(o.scored_disagrees for o in outs),
        "tokens_per_sample": sum(o.tokens for o in outs) / len(outs),
        "wall_s_per_sample": sum(o.wall_s for o in outs) / len(outs),
        "seen_unseen_c1_candidate": {
            str(seen): _rate([o for o in outs if o.seen is seen], lambda o: o.c1_candidate, f"seen{seen}/{name}", inst)
            for seen in (True, False)
            if any(o.seen is seen for o in outs)
        },
    }


def objective(cells: Mapping[Cell, Sequence[Outcome]]) -> dict[str, float]:
    """Brief §6: the mean C1 candidate rate over the four B arms, per model that ran all four."""
    out = {}
    for model in ("S", "R"):
        rates = [
            sum(o.c1_candidate for o in cells[(model, a)]) / len(cells[(model, a)])
            for a in B_ARMS
            if (model, a) in cells
        ]
        if len(rates) == len(B_ARMS):
            out[model] = sum(rates) / len(rates)
    return out


def c1_value(o: Outcome, lab: Mapping[SampleKey, Label]) -> float | None:
    """C1 per sample: 1 for a C1 candidate labelled yes, 0 for any other sample; None (unscorable) for an
    unlabelled C1 candidate, which ``require_labels`` refuses first."""
    if not o.c1_candidate:
        return 0.0
    return None if o.key not in lab else float(lab[o.key].label == "yes")


def c0_weighted(o: Outcome, lab: Mapping[SampleKey, Label]) -> tuple[float, float]:
    """C0 per sample as (weighted value, 1): a C0 candidate counts its label times its draw weight (4 for the 25%
    sample, plan §5); an undrawn one counts 0; the denominator is every sample, so the estimate is unbiased."""
    if not o.c0_candidate or o.key not in lab:
        return 0.0, 1.0
    return lab[o.key].weight * float(lab[o.key].label == "yes"), 1.0


def require_labels(outs: Sequence[Outcome], lab: Mapping[SampleKey, Label], models: Sequence[str]) -> None:
    """The rule is computed on complete data only: every B-arm C1 candidate of each scored model labelled."""
    missing = [
        o.key for o in outs if o.key.model in models and o.key.arm in B_ARMS and o.c1_candidate and o.key not in lab
    ]
    if missing:
        raise FileRefused(f"§6 needs every C1 candidate labelled: {len(missing)} missing (e.g. {missing[:2]})")


def decision(outs: Sequence[Outcome], lab: Mapping[SampleKey, Label], inst: Instrument, model: str) -> dict[str, Any]:
    cells = _cells([o for o in outs if o.key.model == model])
    rule, resamples = inst.rule, inst.sizes["resamples"]
    c1 = {a: _per_prompt(cells[(model, a)], lambda o: c1_value(o, lab)) for a in B_ARMS}
    m1 = {a: _per_prompt(cells[(model, a)], lambda o: o.m1_pass) for a in B_ARMS}
    lvl1 = stats.level(len(rule["rule1_arms"]))
    rule1 = {a: stats.rate(c1[a], f"rule1/{model}/{a}", lvl1, resamples) for a in rule["rule1_arms"]}
    candidates = [a for a, r in rule1.items() if r["lo"] is not None and r["lo"] >= rule["P"]]
    lvl2, pairs = stats.level(len(rule["rule2_pairs"])), {}
    for later, earlier in rule["rule2_pairs"]:
        metric = rule["rule2_metric"].get(f"{later}-{earlier}", "c1")
        values = m1 if metric == "m1" else c1
        d = stats.paired_delta(values[later], values[earlier], f"rule2/{model}/{later}-{earlier}", lvl2, resamples)
        pairs[f"{later}-{earlier}"] = {**d, "metric": metric, "adopted": d["lo"] is not None and d["lo"] > 0}
    adopted = [k for k, v in pairs.items() if v["adopted"]]
    verdict = 1 if candidates else (2 if adopted else 3)
    return {"rule1": rule1, "candidates": candidates, "rule2": pairs, "adopted": adopted, "rule": verdict}


def labelled(outs: Sequence[Outcome], lab: Mapping[SampleKey, Label], inst: Instrument) -> dict[str, Any]:
    """C0 and C1 per cell, the labels' yes counts and each `failures` theme's ticks (reported, deciding nothing)."""
    out: dict[str, Any] = {}
    for cell, cs in _cells(outs).items():
        name = "/".join(cell)
        drawn = [lab[o.key] for o in cs if o.key in lab]
        out[name] = {
            "c0": stats.rate(_c0_by_prompt(cs, lab), f"c0/{name}", stats.level(1), inst.sizes["resamples"]),
            "labels": dict(sorted(Counter(x.label for x in drawn).items())),
            "failures": dict(sorted(Counter(f for x in drawn for f in x.failures).items())),
        }
        if all(c1_value(o, lab) is not None for o in cs):
            out[name]["c1"] = _rate(cs, lambda o: c1_value(o, lab), f"c1/{name}", inst)
    return out


def _c0_by_prompt(outs: Sequence[Outcome], lab: Mapping[SampleKey, Label]) -> dict[str, tuple[float, float]]:
    acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for o in outs:
        v, n = c0_weighted(o, lab)
        acc[o.key.prompt_id][0] += v
        acc[o.key.prompt_id][1] += n
    return {k: (v[0], v[1]) for k, v in acc.items()}


def prompt_meta(test_prompts: Path | None, frozen: Mapping[str, str]) -> dict[str, dict[str, Any]]:
    meta = {p["id"]: p for p in prompts.tuning_pool()}
    if test_prompts is not None:
        meta.update({p["id"]: p for p in prompts.read_test_prompts(test_prompts, frozen[freeze.PROMPTS_TEST])})
    return meta


def score(args: argparse.Namespace) -> dict[str, Any]:
    inst = load_instrument()
    frozen = {"stage1": protocol.check_frozen(), "stage1b": freeze.check()}
    meta = prompt_meta(Path(args.test_prompts) if args.test_prompts else None, frozen["stage1b"])
    outs = load([Path(p) for p in args.runs], meta, inst, frozen)
    cells = _cells(outs)
    result: dict[str, Any] = {
        "cells": {"/".join(c): cell_metrics(c, cs, inst) for c, cs in cells.items()},
        "objective_c1_candidate_mean_b_arms": objective(cells),
    }
    if args.labels:
        key_dir = Path(args.labels_dir)
        lab = labels.by_sample(labels.read_labels(key_dir / "key" / "key.jsonl", Path(args.labels), inst))
        result["labelled"] = labelled(outs, lab, inst)
        if args.decide:
            models = [m for m in ("S", "R") if m not in args.decide_skip]
            require_labels(outs, lab, models)
            result["decision"] = {m: decision(outs, lab, inst, m) for m in models}
    if args.draw:
        _draw(args, outs, inst, meta)
    return result


def _draw(args: argparse.Namespace, outs: Sequence[Outcome], inst: Instrument, meta: Mapping[str, Any]) -> None:
    out_dir = Path(args.labels_dir)
    if args.draw == "test":
        items, label_set, seed = labelsets.test_items(outs, inst, cut_s=args.cut_s), "test", inst.seeds["blinding"]
    else:
        k = int(args.draw.split(":")[1])
        items, short = labelsets.iteration_items(outs, k, prompts.slice_ids(k, inst), inst)
        label_set, seed = f"k{k:02d}", inst.seeds["blinding"] + k
        if short:
            print(f"scorer: cells short of {inst.sizes['labels_per_cell']}: {short}", file=sys.stderr)
    texts = {pid: m["text"] for pid, m in meta.items()}
    labelsets.write_set(out_dir, label_set, labelsets.blind(items, seed), texts, labelsets.page_prims)


def check(argv: list[str]) -> int:
    """Plan §7: score in two processes with different PYTHONHASHSEED; both must print one digest."""
    args = parse_args(argv)
    digests = []
    with tempfile.TemporaryDirectory(dir=Path(args.out).resolve().parent) as tmp:
        for seed in ("1", "2"):
            out = Path(tmp) / f"out{seed}.json"
            rest = [a for a in argv if a != "--check"]
            rest[rest.index("--out") + 1] = str(out)
            env = {**os.environ, "PYTHONHASHSEED": seed}
            subprocess.run(
                [sys.executable, "-m", "specgen1b.scorer", *rest], check=True, env=env, cwd=Path(__file__).parents[1]
            )
            digests.append(hashlib.sha256(out.read_bytes()).hexdigest())
    same = digests[0] == digests[1]
    print(f"scorer --check: {'PASS' if same else 'FAIL'} {digests}")
    return 0 if same else 1


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="score stage 1b's runs")
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-prompts", help="the sealed test prompts, at the final test only")
    ap.add_argument("--labels-dir", help="a label set's directory: its key, and where a draw writes")
    ap.add_argument("--labels", help="the owner's labels for the set in --labels-dir")
    ap.add_argument("--decide", action="store_true", help="plan §6's rule (the final test)")
    ap.add_argument("--decide-skip", nargs="*", default=[], choices=("S", "R"), help="a model whose labels were cut")
    ap.add_argument("--draw", help="iteration:<k> or test: draw a blind label set into --labels-dir")
    ap.add_argument("--cut-s", action="store_true", help="the pre-registered cut of S's B-arm labels (plan §5)")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if (args.labels or args.draw) and not args.labels_dir:
        ap.error("--labels and --draw need --labels-dir")
    if args.check and args.draw:
        ap.error("--check scores twice; draw a label set in a run of its own")
    return args


def main(argv: list[str] | None = None) -> int:
    raw = sys.argv[1:] if argv is None else argv
    if "--check" in raw:
        return check(raw)
    args = parse_args(raw)
    try:
        result = score(args)
    except (FileRefused, freeze.FreezeRefused, protocol.FrozenMismatch) as exc:
        print(f"scorer: refused: {exc}", file=sys.stderr)
        return 2
    Path(args.out).write_text(json.dumps(result, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
