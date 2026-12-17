"""Score stage 1c's R&D runs (brief §7, §9; plan step 5). Throwaway spike code, never imported by ``src/``.

One scoring reads one run set (``runsets.load``), every outcome re-derived from the raw replies (``rescore``):

- **An R&D step's batches:** per pipeline, its samples and batches, M1, C1 candidates, calls by role and per C1
  candidate (list and geometry apart from rounds, so T3's cost is read apart from T2's; review N-5), tokens, wall
  time, ``parts_budget`` refusals (O164's per-step count), re-derivations that disagree with the record, and step
  P's two counts (C4, A8). With the step's label sets (the owner's: brief §7, the owner labels R&D), each pipeline's
  yes and not-yes by main reason over its C1 candidates, and C1 (yes over the samples of the batches labelled; a
  label on a sample that is no longer a candidate, after a rescore, is counted apart and never as a yes). These are
  counts for the owner's judgement (brief §7), not a test: about 20 prompts can't resolve effects near 0.10.
- **Panel runs:** re-derived and checked, and counted by pipeline only; nothing on the panel is scored (brief §7).

``--close <step>`` closes the step's labels by O189's rule (``closed``). Runs of a closed step's batches it didn't
close on are refused.

``--draw <dir>`` writes one batch's blind label set (``labels``) into a new ``<dir>``, from complete runs of at least
two pipelines. ``--check`` scores in two processes under different ``PYTHONHASHSEED``s, passes only if both write one
digest (brief §9), and then writes that result to ``--out``. It is a smoke test: the result is counts, so an order
bug shows less there than in the replay's messages digests and the draw's blind order, which are held per call.

    python -m specgen1c.scorer --runs <run files> --out <json> [--labels <set dir>...] [--draw <set dir>]
        [--rescore-on-this-tree] [--check] [--close <step>]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from specgen1b.strict import FileRefused

from specgen1c import closed, labels, runsets
from specgen1c.labels import Label
from specgen1c.outcomes import Outcome
from specgen1c.records import SampleKey
from specgen1c.seeds import ROUND


def _per(n: int | float, d: int) -> float | None:
    return None if d == 0 else n / d


def _calls(outs: Sequence[Outcome]) -> dict[str, int]:
    total: Counter[str] = Counter()
    for o in outs:
        total.update(o.calls)
    return dict(sorted(total.items()))


def pipeline_counts(outs: Sequence[Outcome]) -> dict[str, Any]:
    """One pipeline's counts over the step's batches read."""
    c1 = sum(o.c1_candidate for o in outs)
    calls = _calls(outs)
    rounds = calls.get(ROUND, 0)
    every = sum(calls.values())
    return {
        "samples": len(outs),
        "batches": sorted({o.batch for o in outs if o.batch is not None}),
        "m1": sum(o.m1_pass for o in outs),
        "c1_candidates": c1,
        "calls": calls,
        "calls_per_c1_candidate": {"without_rounds": _per(every - rounds, c1), "all": _per(every, c1)},
        "tokens": sum(o.tokens for o in outs),
        "wall_s": round(math.fsum(o.wall_s for o in outs), 1),
        "parts_budget_refusals": sum(o.budget_refusals for o in outs),
        "scored_disagrees": sum(o.scored_disagrees for o in outs),
        "verdicts_disagree": sum(o.verdicts_disagree for o in outs),
        "step_p": {
            "oor_repeat_samples": sum(o.oor_repeat for o in outs),
            "long_overlap_samples": sum(o.long_overlap for o in outs),
        },
    }


def _by_name(outs: Sequence[Outcome]) -> dict[str, list[Outcome]]:
    found: dict[str, list[Outcome]] = defaultdict(list)
    for o in outs:
        found[o.name].append(o)
    return dict(sorted(found.items()))


def labelled(outs: Sequence[Outcome], lab: Mapping[SampleKey, Label], sets: set[str], kind: str) -> dict[str, Any]:
    """One pipeline's labels over the batches whose sets were read: yes and not-yes by main reason on its C1
    candidates, its candidates unlabelled, its labelled samples that aren't candidates on this tree (a rescore,
    counted apart), and C1, yes over those batches' samples."""
    read = [o for o in outs if o.batch is not None and labels.set_name(kind, o.batch) in sets]
    got = [lab[o.key] for o in read if o.c1_candidate and o.key in lab]
    yes = sum(x.value == "yes" for x in got)
    return {
        "samples": len(read),
        "yes": yes,
        "not_yes": dict(sorted(Counter(str(x.reason) for x in got if x.value == "not_yes").items())),
        "unlabelled_candidates": sum(o.c1_candidate and o.key not in lab for o in read),
        "labelled_not_candidates": sum(o.key in lab and not o.c1_candidate for o in read),
        "c1": _per(yes, len(read)),
    }


def read_label_sets(dirs: Sequence[Path], rs: runsets.RunSet) -> tuple[dict[SampleKey, Label], set[str]]:
    """Every label of the step's sets and the sets read: each set the owner's (brief §7) and one of the batches
    read, each label's sample one of the runs' and of its set's batch, no sample labelled twice."""
    batch = {o.key: o.batch for o in rs.outcomes}
    sets = {labels.set_name(rs.kind, b) for b in batch.values() if b is not None}
    out: dict[SampleKey, Label] = {}
    read: set[str] = set()
    for d in dirs:
        rater, found = labels.read_labels(d / "key" / "key.jsonl", d / "labels.jsonl")
        key = labels.read_key(d / "key" / "key.jsonl")
        closed.check_labels(key.label_set, key.draw, closed.labels_digest(d / "labels.jsonl"))  # O189
        if rater != "owner":
            raise FileRefused(f"{d.name}: a {rater}'s labels; the owner labels R&D (brief §7)")
        for lab in found.values():
            if lab.label_set not in sets:
                raise FileRefused(
                    f"{d.name}: label set {lab.label_set} isn't one of these runs' batches {sorted(sets)}"
                )
            if lab.sample not in batch:
                raise FileRefused(f"{d.name}: a label of {lab.sample}, a sample these runs don't hold")
            b = batch[lab.sample]
            if b is None or labels.set_name(rs.kind, b) != lab.label_set:
                raise FileRefused(f"{d.name}: {lab.sample} is batch {b}'s, not set {lab.label_set}'s")
            if lab.sample in out:
                raise FileRefused(f"{d.name}: {lab.sample} is labelled in two sets")
            out[lab.sample] = lab
            read.add(lab.label_set)
    return out, read


def load(args: argparse.Namespace) -> runsets.RunSet:
    paths = [Path(p) for p in args.runs]
    for path in paths:
        if not path.is_file():
            raise FileRefused(f"{path} isn't a run file")
    rs = runsets.load(
        paths, runsets.dev_meta(), now=runsets.current_tree(), rescore_on_this_tree=args.rescore_on_this_tree
    )
    if rs.kind != runsets.PANEL:  # O189: a closed step's runs only as it closed
        closed.check_runs(rs.kind, {o.batch for o in rs.outcomes if o.batch is not None}, rs.digests.values())
    return rs


def score(rs: runsets.RunSet, args: argparse.Namespace) -> dict[str, Any]:
    by_name = _by_name(rs.outcomes)
    result: dict[str, Any] = {
        "run_set": {
            "kind": rs.kind,
            "pipelines": dict(rs.digests),
            "incomplete_runs": dict(rs.incomplete),
            "rescored_on_a_moved_tree": {k: list(v) for k, v in sorted(rs.moved.items())},
        }
    }
    if rs.kind == runsets.PANEL:
        result["panel_samples"] = {name: len(outs) for name, outs in by_name.items()}
    else:
        result["pipelines"] = {name: pipeline_counts(outs) for name, outs in by_name.items()}
        if args.labels:
            lab, sets = read_label_sets([Path(d) for d in args.labels], rs)
            result["label_sets"] = sorted(sets)
            result["labels"] = {name: labelled(outs, lab, sets, rs.kind) for name, outs in by_name.items()}
    return result


def draw(out_dir: Path, rs: runsets.RunSet, meta: Mapping[str, Mapping[str, Any]]) -> None:
    """One batch's label set: every C1 candidate of its complete runs, at least two pipelines' together, so the set
    is blind to arm (brief §7)."""
    batches = sorted({o.batch for o in rs.outcomes if o.batch is not None})
    if rs.kind == runsets.PANEL or len(batches) != 1:
        raise FileRefused(f"a label set is one R&D batch's; these runs are {rs.kind}'s batches {batches}")
    if rs.incomplete:
        raise FileRefused(f"a label set is drawn from complete runs; these stopped short: {dict(rs.incomplete)}")
    if len(rs.digests) < 2:
        raise FileRefused(
            f"a label set holds the batch's pipelines together, blind to arm; these runs are {list(rs.digests)}'s alone"
        )
    closed.check_unlabelled(labels.set_name(rs.kind, batches[0]))  # O189: a closed step draws nothing
    drawn = [o for o in rs.outcomes if o.c1_candidate]
    n = labels.write_set(out_dir, labels.set_name(rs.kind, batches[0]), drawn, {k: m["text"] for k, m in meta.items()})
    print(f"scorer: drew set {labels.set_name(rs.kind, batches[0])}: {n} items into {out_dir}", file=sys.stderr)


def close(rs: runsets.RunSet, args: argparse.Namespace) -> list[str]:
    """Close the step's labels by O189's rule: complete runs, each batch's set read and drawn from exactly these runs'
    C1 candidates, every candidate labelled. The record keeps these runs' pipelines and each set's draw and labels
    digests, so nothing else of the step is shown, drawn, labelled or scored after (review 5p, delta D1). Returns the
    sets it closed on."""
    if rs.kind != args.close:
        raise FileRefused(f"--close {args.close} reads that step's batch runs; these are {rs.kind}'s")
    if rs.incomplete:
        raise FileRefused(f"a step closes on complete runs; these stopped short: {dict(rs.incomplete)}")
    lab, sets = read_label_sets([Path(d) for d in args.labels or []], rs)
    every = {labels.set_name(rs.kind, o.batch) for o in rs.outcomes if o.batch is not None}
    if sets != every:
        raise FileRefused(f"a step closes on every batch's labels; no labels read for {sorted(every - sets)}")
    seals: dict[str, closed.Seal] = {}
    for d in args.labels or []:
        key = labels.read_key(Path(d) / "key" / "key.jsonl")
        if key.label_set in seals:  # one seal per set: its labels are closed as one file (review 5p, delta 2 S2)
            raise FileRefused(
                f"set {key.label_set} is in two label directories; close on the one holding all its labels"
            )
        b = labels.set_batch(key.label_set)
        drawn = {o.key for o in rs.outcomes if o.c1_candidate and b is not None and o.batch == b[1]}
        if set(key.samples.values()) != drawn:
            raise FileRefused(
                f"set {key.label_set} was drawn from other runs than these: pass the runs it was drawn from"
            )
        seals[key.label_set] = closed.Seal(key.draw, closed.labels_digest(Path(d) / "labels.jsonl"))
    left = sorted(str(o.key) for o in rs.outcomes if o.c1_candidate and o.key not in lab)
    if left:
        raise FileRefused(f"a step closes when every C1 candidate is labelled; {len(left)} aren't, {left[0]} first")
    closed.write_closed(closed.close(closed.read_closed(), args.close, rs.digests.values(), seals))
    return sorted(sets)


def _with_out(argv: Sequence[str], out: Path) -> list[str]:
    """The arguments again, every path absolute (the children run from ``spikes/``), ``--out`` replaced."""
    args = parse_args(list(argv))
    rest = ["--runs", *(str(Path(p).resolve()) for p in args.runs), "--out", str(out)]
    if args.labels:
        rest += ["--labels", *(str(Path(d).resolve()) for d in args.labels)]
    if closed.CLOSED.resolve() != closed.TREE.resolve():  # the children read the record the parent reads
        rest += ["--closed-record", str(closed.CLOSED.resolve())]
    return rest + (["--rescore-on-this-tree"] if args.rescore_on_this_tree else [])


def check(argv: list[str]) -> int:
    """Brief §9: two processes under different PYTHONHASHSEEDs must write one digest."""
    args = parse_args(argv)
    digests = []
    with tempfile.TemporaryDirectory(dir=Path(args.out).resolve().parent) as tmp:
        for seed in ("1", "2"):
            out = Path(tmp) / f"out{seed}.json"
            done = subprocess.run(
                [sys.executable, "-m", "specgen1c.scorer", *_with_out(argv, out)],
                env={**os.environ, "PYTHONHASHSEED": seed, "PYTHONDONTWRITEBYTECODE": "1"},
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
        if same:
            shutil.copyfile(out, args.out)
    print(f"scorer --check: {'PASS' if same else 'FAIL'} {digests}" + (f", written to {args.out}" if same else ""))
    return 0 if same else 1


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="score stage 1c's R&D runs")
    ap.add_argument("--runs", nargs="+", required=True, help="one R&D step's batch runs, or panel runs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--labels", nargs="+", help="label set directories, each holding key/key.jsonl and labels.jsonl")
    ap.add_argument("--draw", help="write one batch's blind label set into this directory")
    ap.add_argument("--rescore-on-this-tree", action="store_true", help="score runs made on another tree")
    ap.add_argument("--check", action="store_true")
    ap.add_argument(
        "--closed-record",
        metavar="PATH",
        help="the closed record to read (O189), closing at least what the tree's state/closed.yaml does",
    )
    ap.add_argument("--close", metavar="STEP", help="close this R&D step's labels (O189), on its runs and label sets")
    args = ap.parse_args(argv)
    if args.check and (args.draw or args.close):
        ap.error("--check scores twice; draw a label set or close a step in a run of its own")
    if args.draw and args.close:
        ap.error("draw a label set and close its step in two runs: the set is labelled between them")
    return args


def main(argv: list[str] | None = None) -> int:
    raw = sys.argv[1:] if argv is None else argv
    args = parse_args(raw)
    if not Path(args.out).resolve().parent.is_dir():
        print(f"scorer: refused: --out {args.out}'s directory doesn't exist", file=sys.stderr)
        return 2
    try:
        if args.closed_record:
            closed.check_no_weaker(Path(args.closed_record))
            closed.CLOSED = Path(args.closed_record)  # this process's record: --check hands its children the parent's
        if args.check:
            return check(raw)
        rs = load(args)
        result = score(rs, args)
        if args.closed_record:
            result["closed_record"] = args.closed_record  # named as given, so the choice is never unseen
        if args.draw:
            draw(Path(args.draw), rs, runsets.dev_meta())
        if args.close:
            result["closed"] = {args.close: close(rs, args)}
    except (FileRefused, FileExistsError) as exc:
        print(f"scorer: refused: {exc}", file=sys.stderr)
        return 2
    Path(args.out).write_text(json.dumps(result, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
