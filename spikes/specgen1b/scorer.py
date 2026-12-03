"""Score stage 1b's runs (brief §5, §8; plan §4, §5, §6). Throwaway spike code, never imported by ``src/``.

One scoring reads one run set (``runset.load``): every verdict re-derived from the raw replies. Per (model, arm) it
reports M1, S1 (M1 passes with no step 5 fault, ``too_small`` included), S2 (each code at the scored attempt, steps 2
to 5), S3 (the diagnostics), the attempts used, the C0 and C1 candidate rates, and the iteration's objective, the mean
C1 candidate rate over the four B arms. With labels it adds C0 and C1 (brief §5): each labelled candidate counts its
draw weight (the inverse of its chance of being drawn), so a cell's estimate is unbiased; a cell whose draw can't
support an estimate reports None and why. At the final test, plan §6's rule per model:
1. any B arm whose precision and cost clear the instrument's bars (brief §8, O106) becomes the Phase 6 caller
   candidate;
2. each hypothesis on its pair (H1: B1 - B0, H2: B2 - B1, both on C1; H3: B3 - B2 on M1), at 98.33%: a paired Δ that
   excludes zero with the later arm higher is adopted into the generator's loop;
3. otherwise, neither.
C2 and the A3 rerun are reported beside the rule and never in it (O58; brief §6); the rule's arms are the local B arms
(``arms.B_ARMS``, held by ``instrument.read_instrument``). A model cut at the draw (plan §5) is read from the test key.

    python -m specgen1b.scorer --runs <one run set> --out <json> [--test-prompts <file>]
        [--labels-dir <set dir> --labels <labels.jsonl> [--decide]] [--draw iteration:<k> | --draw test [--cut-s]]
        [--rescore-on-this-tree] [--check]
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
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import drift, freeze, labels, labelsets, prompts, provenance, runset, stats
from specgen1b.arms import A3_RERUN, B_ARMS
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.labels import Label
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey
from specgen1b.strict import FileRefused

Cell = tuple[str, str]  # (model, arm)
Labels = Mapping[SampleKey, Label]


def _cells(outs: Sequence[Outcome]) -> dict[Cell, list[Outcome]]:
    cells: dict[Cell, list[Outcome]] = defaultdict(list)
    for o in outs:
        cells[(o.key.model, o.key.arm)].append(o)
    return dict(sorted(cells.items()))


def _per_prompt(outs: Iterable[Outcome], value: Callable[[Outcome], Any]) -> dict[str, tuple[float, float]]:
    """(Σ value, count) per prompt, skipping samples whose value is None."""
    acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for o in outs:
        v = value(o)
        if v is not None:
            acc[o.key.prompt_id][0] += float(v)
            acc[o.key.prompt_id][1] += 1.0
    return {k: (v[0], v[1]) for k, v in acc.items()}


def _rate(outs: Iterable[Outcome], value: Callable[[Outcome], Any], name: str, inst: Instrument) -> dict[str, Any]:
    return stats.rate(_per_prompt(outs, value), name, stats.level(1), inst)


def cell_metrics(cell: Cell, outs: Sequence[Outcome], inst: Instrument) -> dict[str, Any]:
    name = "/".join(cell)
    passing = [o for o in outs if o.m1_pass]
    diag = [o for o in passing if o.components is not None]
    return {
        "samples": len(outs),
        "m1": _rate(outs, lambda o: o.m1_pass, f"m1/{name}", inst),
        "s1_rules_pass": _rate(passing, lambda o: o.step5_faults == 0, f"s1/{name}", inst),
        "s2_fault_mix": dict(sorted(Counter(c for o in outs for c in o.s2_codes).items())),
        "s3_more_than_one_component": sum((o.components or 0) > 1 for o in diag) / len(diag) if diag else None,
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


def c1_value(o: Outcome, lab: Labels) -> float | None:
    """C1 at the final test, where every C1 candidate is labelled: 1 for one labelled yes, 0 for any other sample;
    None for an unlabelled candidate, which ``require_labels`` refuses first."""
    if not o.c1_candidate:
        return 0.0
    return None if o.key not in lab else float(lab[o.key].label == "yes")


def weighted(o: Outcome, lab: Labels, candidate: Callable[[Outcome], bool]) -> float:
    """A composite's value for one sample, weighted by its draw: a drawn candidate counts its label times the inverse
    of its chance of being drawn; an undrawn one counts 0, the drawn ones standing for it (Horvitz-Thompson)."""
    if not candidate(o) or o.key not in lab:
        return 0.0
    return lab[o.key].weight * float(lab[o.key].label == "yes")


def estimable(
    cell: Cell, cs: Sequence[Outcome], lab: Labels, *, label_set: str, drawn: set[SampleKey]
) -> dict[str, str | None]:
    """Which composites a cell's draw supports, and why not, per composite (build round 1, X1, WB2; delta 1, WD1). Every
    item drawn from the cell must be labelled, since each label's weight stands for the undrawn candidates on the
    assumption that every drawn one came back. C1 needs its candidates drawn; C0 needs every C0 candidate drawable,
    which only the A3 rerun's draws (from C0 candidates) and the final test's B arms (every C1 candidate and the 25% of
    the rest) give."""
    here = [o for o in cs if o.key in drawn]
    unlabelled = sum(o.key not in lab for o in here)
    if not here or unlabelled:
        why = f"{unlabelled} of {len(here)} drawn items unlabelled" if here else "not drawn in this set"
        return {"c1": why, "c0": why}
    test_b = label_set == labels.TEST_SET and cell[1] in B_ARMS
    return {"c1": None, "c0": None if cell[1] == A3_RERUN or test_b else "the draw covers only C1 candidates"}


def require_complete(outs: Sequence[Outcome], ctx: runset.Context, inst: Instrument, models: Sequence[str]) -> None:
    """Plan §6's rule reads complete runs only (owner, 2026-11-30; build delta 2, SA2, XN6): the final test's, every
    arm the rule reads present for each decided model, and no B-arm or C2 run that stopped short."""
    if ctx.split != "test":
        raise FileRefused(f"plan §6's rule reads the final test's runs, not a {ctx.split} run set")
    rule = inst.rule
    arms = sorted({*rule["rule1_arms"], *(a for pair in rule["rule2_pairs"] for a in pair)})
    present = {(o.key.model, o.key.arm) for o in outs}
    absent = [f"{m}/{a}" for m in models for a in arms if (m, a) not in present]
    if absent:
        raise FileRefused(f"plan §6's rule needs every arm it reads; no runs of {absent}")
    short = {name: missing for name, what, missing in ctx.incomplete if what == "b-arms"}  # C2 stops at its cap (O58)
    if short:
        raise FileRefused(f"plan §6's rule reads complete runs; these stopped short (prompts missing): {short}")


def require_labels(outs: Sequence[Outcome], lab: Labels, models: Sequence[str]) -> None:
    """The rule is computed on complete data only: every B-arm C1 candidate of each decided model labelled."""
    missing = [
        o.key for o in outs if o.key.model in models and o.key.arm in B_ARMS and o.c1_candidate and o.key not in lab
    ]
    if missing:
        raise FileRefused(f"§6 needs every C1 candidate labelled: {len(missing)} missing (e.g. {missing[:2]})")


def precision_value(o: Outcome, lab: Labels) -> float | None:
    """A sample's part in rule 1's precision (brief §8): a C1 candidate's label, 1 for yes; None for any other
    sample, which the game's caller never shows."""
    if not o.c1_candidate or o.key not in lab:
        return None
    return float(lab[o.key].label == "yes")


def _calls_and_deliveries(outs: Iterable[Outcome]) -> dict[str, tuple[float, float]]:
    """(model calls, C1 candidates) per prompt: rule 1's cost, calls per delivered object (brief §8)."""
    acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for o in outs:
        acc[o.key.prompt_id][0] += o.attempts
        acc[o.key.prompt_id][1] += float(o.c1_candidate)
    return {k: (v[0], v[1]) for k, v in acc.items()}


def rule1_arm(outs: Sequence[Outcome], lab: Labels, inst: Instrument, name: str) -> dict[str, Any]:
    """Brief §8's rule 1 for one arm, at the instrument's bars (`P_q`, `C_max`; O106): precision's exact lower
    bound and cost's bootstrap upper bound, each at the rule's level, both required."""
    unlabelled = [o.key for o in outs if o.c1_candidate and o.key not in lab]
    if unlabelled:
        raise FileRefused(f"rule 1 reads every C1 candidate's label: {len(unlabelled)} missing (e.g. {unlabelled[0]})")
    rule, lvl = inst.rule, stats.level(len(inst.rule["rule1_arms"]))
    precision = stats.precision(_per_prompt(outs, lambda o: precision_value(o, lab)), lvl)
    cost = stats.calls_per(_calls_and_deliveries(outs), f"rule1/cost/{name}", lvl, inst)
    holds = (
        precision["lo"] is not None and precision["lo"] >= rule["P_q"],
        cost["hi"] is not None and cost["hi"] <= rule["C_max"],
    )
    return {"precision": precision, "cost": cost, "candidate": all(holds)}


def decision(outs: Sequence[Outcome], lab: Labels, inst: Instrument, model: str) -> dict[str, Any]:
    cells = _cells([o for o in outs if o.key.model == model])
    rule = inst.rule
    c1 = {a: _per_prompt(cells[(model, a)], lambda o: c1_value(o, lab)) for a in B_ARMS}
    m1 = {a: _per_prompt(cells[(model, a)], lambda o: o.m1_pass) for a in B_ARMS}
    rule1 = {a: rule1_arm(cells[(model, a)], lab, inst, f"{model}/{a}") for a in rule["rule1_arms"]}
    candidates = [a for a, r in rule1.items() if r["candidate"]]
    lvl2, pairs = stats.level(len(rule["rule2_pairs"])), {}
    for later, earlier in rule["rule2_pairs"]:
        metric = rule["rule2_metric"].get(f"{later}-{earlier}", "c1")
        values = m1 if metric == "m1" else c1
        d = stats.paired_delta(values[later], values[earlier], f"rule2/{model}/{later}-{earlier}", lvl2, inst)
        pairs[f"{later}-{earlier}"] = {**d, "metric": metric, "adopted": d["lo"] is not None and d["lo"] > 0}
    adopted = [k for k, v in pairs.items() if v["adopted"]]
    verdict = 1 if candidates else (2 if adopted else 3)
    return {"rule1": rule1, "candidates": candidates, "rule2": pairs, "adopted": adopted, "rule": verdict}


def labelled(
    outs: Sequence[Outcome],
    lab: Labels,
    inst: Instrument,
    *,
    label_set: str,
    drawn: set[SampleKey],
    pop: set[str] | None,
) -> dict[str, Any]:
    """C0 and C1 per cell where the draw supports them, the labels' counts and each `failures` theme's ticks. An
    iteration's set is drawn from its slice's prompts only, so each cell's population is the slice's samples, ``pop``
    (delta 1, XD1: the A3 rerun runs the whole dev pool); None at the final test."""
    out: dict[str, Any] = {}
    for cell, every in _cells(outs).items():
        cs = every if pop is None else [o for o in every if o.key.prompt_id in pop]
        name, why = "/".join(cell), estimable(cell, cs, lab, label_set=label_set, drawn=drawn)
        got = [lab[o.key] for o in cs if o.key in lab]
        row: dict[str, Any] = {
            "samples": len(cs),
            "labels": dict(sorted(Counter(x.label for x in got).items())),
            "failures": dict(sorted(Counter(f for x in got for f in x.failures).items())),
        }
        for comp, cand in (("c1", _c1_cand), ("c0", _c0_cand)):
            row[comp] = (
                {"rate": None, "why": why[comp]}
                if why[comp]
                else _rate(cs, _weighted_by(lab, cand), f"{comp}/{name}", inst)
            )
        out[name] = row
    return out


def _weighted_by(lab: Labels, candidate: Callable[[Outcome], bool]) -> Callable[[Outcome], float]:
    return lambda o: weighted(o, lab, candidate)


def _c1_cand(o: Outcome) -> bool:
    return o.c1_candidate


def _c0_cand(o: Outcome) -> bool:
    return o.c0_candidate


def prompt_meta(
    test_prompts: Path | None, frozen: Mapping[str, str]
) -> tuple[dict[str, dict[str, Any]], list[str] | None]:
    """Every prompt's metadata by id, and the sealed test file's ids in its order (None without the file)."""
    meta = {p["id"]: p for p in prompts.tuning_pool()}
    if test_prompts is None:
        return meta, None
    test = prompts.read_test_prompts(test_prompts, frozen[freeze.PROMPTS_TEST])
    meta.update({p["id"]: p for p in test})
    return meta, [p["id"] for p in test]


def score(args: argparse.Namespace) -> dict[str, Any]:
    inst = load_instrument()
    frozen = {"stage1": protocol.check_frozen(), "stage1b": freeze.check()}
    meta, test_ids = prompt_meta(Path(args.test_prompts) if args.test_prompts else None, frozen["stage1b"])
    now = provenance.engine()
    paths = [Path(p) for p in args.runs]
    outs, ctx = runset.load(paths, meta, inst, frozen, now, rescore=args.rescore_on_this_tree, test_ids=test_ids)
    cells = _cells(outs)
    result: dict[str, Any] = {
        "run_set": {
            "split": ctx.split,
            "iteration": ctx.iteration,
            "rescored_on_a_moved_tree": list(ctx.moved),
            "incomplete_runs": {name: missing for name, _, missing in ctx.incomplete},
        },
        "cells": {"/".join(c): cell_metrics(c, cs, inst) for c, cs in cells.items()},
        "objective_c1_candidate_mean_b_arms": objective(cells),
        "drift_vs_stage1": drift.compare(outs, ctx.a3_dev_attempts, inst, protocol.load_arms()),
    }
    if args.labels:
        result.update(_labels(args, outs, inst, ctx))
    if args.draw:
        _draw(args, outs, inst, meta, ctx)
    return result


def _labels(args: argparse.Namespace, outs: Sequence[Outcome], inst: Instrument, ctx: runset.Context) -> dict[str, Any]:
    key_path = Path(args.labels_dir) / "key" / "key.jsonl"
    label_set, cut, key = labels.read_key(key_path)
    wanted = labels.set_name(ctx.split, ctx.iteration)
    if label_set != wanted:
        raise FileRefused(f"label set {label_set} isn't this {ctx.split} run set's ({wanted or 'none'}; delta 1, WD2)")
    lab = labels.by_sample(labels.read_labels(key_path, Path(args.labels), inst))
    drawn = {SampleKey(r["pack"], r["model"], r["arm"], r["prompt_id"], r["seed"]) for r in key.values()}
    pop = None if ctx.iteration is None else set(prompts.slice_ids(ctx.iteration, inst))
    found: dict[str, Any] = {"labelled": labelled(outs, lab, inst, label_set=label_set, drawn=drawn, pop=pop)}
    if args.decide:
        models = [m for m in ("S", "R") if m not in cut]
        require_complete(outs, ctx, inst, models)
        require_labels(outs, lab, models)
        found["decision"] = {m: decision(outs, lab, inst, m) for m in models}
        found["decision_cut"] = list(cut)
    return found


def _draw(
    args: argparse.Namespace, outs: Sequence[Outcome], inst: Instrument, meta: Mapping[str, Any], ctx: runset.Context
) -> None:
    out_dir = Path(args.labels_dir)
    if args.draw == "test":
        if ctx.split != "test":
            raise FileRefused(f"the test set's labels are drawn from the final test's runs, not a {ctx.split} run set")
        items, label_set, seed = (
            labelsets.test_items(outs, inst, cut_s=args.cut_s),
            labels.TEST_SET,
            inst.seeds["blinding"],
        )
        cut = ["S"] if args.cut_s else []
    else:
        k = int(args.draw.split(":")[1])
        if (ctx.split, ctx.iteration) != ("tuning", k):
            raise FileRefused(f"iteration {k}'s labels are drawn from its own runs, not {ctx.split} {ctx.iteration}")
        items, short = labelsets.iteration_items(outs, k, prompts.slice_ids(k, inst), inst)
        label_set, seed, cut = labels.iteration_set(k), inst.seeds["blinding"] + k, []
        if short:
            print(f"scorer: cells short of {inst.sizes['labels_per_cell']}: {short}", file=sys.stderr)
    texts = {pid: m["text"] for pid, m in meta.items()}
    labelsets.write_set(out_dir, label_set, labelsets.blind(items, seed), texts, labelsets.page_prims, cut=cut)


def _with_out(argv: Sequence[str], out: Path) -> list[str]:
    """The arguments again, every path made absolute (the children run from ``spikes/``), and ``--out`` replaced."""
    args = parse_args(list(argv))
    rest = ["--runs", *(str(Path(p).resolve()) for p in args.runs), "--out", str(out)]
    for flag, value in (
        ("--test-prompts", args.test_prompts),
        ("--labels-dir", args.labels_dir),
        ("--labels", args.labels),
    ):
        if value:
            rest += [flag, str(Path(value).resolve())]
    rest += [f for f, on in (("--decide", args.decide), ("--rescore-on-this-tree", args.rescore_on_this_tree)) if on]
    return rest


def check(argv: list[str]) -> int:
    """Plan §7: score in two processes with different PYTHONHASHSEED; both must write one digest."""
    args = parse_args(argv)
    digests = []
    with tempfile.TemporaryDirectory(dir=Path(args.out).resolve().parent) as tmp:
        for seed in ("1", "2"):
            out = Path(tmp) / f"out{seed}.json"
            env = {**os.environ, "PYTHONHASHSEED": seed}
            done = subprocess.run(
                [sys.executable, "-m", "specgen1b.scorer", *_with_out(argv, out)],
                env=env,
                cwd=Path(__file__).parents[1],
                check=False,
                capture_output=True,
                text=True,
            )
            if done.returncode != 0:
                print(f"scorer --check: refused: the scoring under PYTHONHASHSEED={seed} failed:\n{done.stderr}")
                return 2
            digests.append(hashlib.sha256(out.read_bytes()).hexdigest())
    same = digests[0] == digests[1]
    print(f"scorer --check: {'PASS' if same else 'FAIL'} {digests}")
    return 0 if same else 1


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="score stage 1b's runs")
    ap.add_argument("--runs", nargs="+", required=True, help="one run set: an iteration's, or the final test's")
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-prompts", help="the sealed test prompts, at the final test only")
    ap.add_argument("--labels-dir", help="a label set's directory: its key, and where a draw writes")
    ap.add_argument("--labels", help="the owner's labels for the set in --labels-dir")
    ap.add_argument("--decide", action="store_true", help="plan §6's rule (the final test; needs --labels)")
    ap.add_argument("--draw", help="iteration:<k> or test: draw a blind label set into --labels-dir")
    ap.add_argument("--cut-s", action="store_true", help="the pre-registered cut of S's B-arm labels (plan §5)")
    ap.add_argument("--rescore-on-this-tree", action="store_true", help="score runs made on another src or data tree")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if (args.labels or args.draw) and not args.labels_dir:
        ap.error("--labels and --draw need --labels-dir")
    if args.decide and not args.labels:
        ap.error("--decide needs --labels: the rule reads labelled C1")
    if args.cut_s and args.draw != "test":
        ap.error("--cut-s is the final test's draw's (plan §5)")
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
    except (FileRefused, FileExistsError, freeze.FreezeRefused, protocol.FrozenMismatch) as exc:
        print(f"scorer: refused: {exc}", file=sys.stderr)
        return 2
    Path(args.out).write_text(json.dumps(result, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
