"""Which run files one scoring reads, and that they form one run set (build round 1, DB1, WB1, X4; DB2, X5).

A scoring reads one context: iteration k's tuning runs with the dev A3 rerun, or the final test's runs (B arms, C2
and the test A3 rerun), or the A3 rerun alone. A file of another split or iteration, a second pack among the B-arm and
C2 runs, a run whose kind doesn't match its arm, or a run of other prompts or another seed than its kind samples is
refused, so no number mixes iterations, packs or populations. A run that stopped short is scored and named; plan §6's
rule refuses one (owner, 2026-11-30; build delta 2, SA2). Each file's record of the tree outside the freezes is held
to the tree scoring on (``provenance.drift``); a moved tree is refused unless the scoring asks to rescore on it, and
then the output names every file that moved.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import outcomes, prompts, provenance
from specgen1b.arms import A3_PACK, A3_RERUN, B_ARMS, HOSTED
from specgen1b.instrument import Instrument
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey, read_run
from specgen1b.strict import FileRefused

A3_SPLIT_FOR = {"tuning": "dev", "test": "test"}  # the A3 rerun read beside each B-arm split


@dataclass(frozen=True)
class Context:
    split: str  # tuning, dev (the A3 rerun alone) or test
    iteration: int | None
    moved: tuple[str, ...]  # files whose recorded tree differs from the one scored on (only with rescore)
    incomplete: tuple[tuple[str, str, int], ...] = ()  # (file, run kind, prompts missing), for runs that stopped short
    # The dev A3 rerun's attempts by sample, as this load validated them, for the replay against stage 1 (O106).
    a3_dev_attempts: Mapping[SampleKey, Sequence[Mapping[str, Any]]] = field(default_factory=dict)


@dataclass(frozen=True)
class _Against:
    """What each run file is held to: the sealed test ids, the frozen files, the tree scored on, the rescore flag."""

    test_ids: Sequence[str] | None
    frozen: Mapping[str, Any]
    now: Mapping[str, Any]
    rescore: bool


def _context(heads: Sequence[Mapping[str, Any]]) -> tuple[str, int | None]:
    b = {(h["run"]["split"], h["run"]["iteration"]) for h in heads if h["run"]["what"] != "a3-rerun"}
    a3 = {h["run"]["split"] for h in heads if h["run"]["what"] == "a3-rerun"}
    if len(b) > 1:
        raise FileRefused(f"the runs hold more than one split or iteration {sorted(map(str, b))}: score one at a time")
    if b:
        ((split, iteration),) = b
        if a3 - {A3_SPLIT_FOR[split]}:
            raise FileRefused(f"a {split} scoring reads the A3 rerun of {A3_SPLIT_FOR[split]}, not {sorted(a3)}")
        return split, iteration
    if len(a3) != 1:
        raise FileRefused(f"the A3 reruns are of {sorted(a3)} splits: score one at a time")
    return a3.pop(), None


def _one_file_per_cell(read: Sequence[tuple[Path, Mapping[str, Any], Any]], models: Iterable[str], c2: str) -> None:
    """Each run file one of the engine's models (stage 1's `arms.yaml`), or for C2 only the instrument's hosted model
    (O109), and one file per run: a run is one file (records), so no number reads a cell split across files or a model
    nothing pins (build O106 review)."""
    known, seen = set(models), dict[tuple[Any, ...], str]()
    for path, head, _ in read:
        run = head["run"]
        model, cell = head["model"]["id"], (head["model"]["id"], head["arm"], run["split"], run["iteration"])
        allowed = {c2} if head["arm"] in HOSTED else known
        if model not in allowed:
            raise FileRefused(f"{path.name}: model {model!r} isn't arm {head['arm']}'s, one of {sorted(allowed)}")
        if cell in seen:
            raise FileRefused(f"{path.name} and {seen[cell]} are two run files of one run, {model}/{head['arm']}")
        seen[cell] = path.name


def _pinned_pack(heads: Sequence[Mapping[str, Any]], pinned: str) -> None:
    """Every final-test run of a B arm or C2 is on the frozen pack (plan §5; O107), not merely on one pack."""
    off = sorted({h["pack"]["key"] for h in heads if h["run"]["split"] == "test" and h["run"]["what"] != "a3-rerun"})
    if any(key != pinned for key in off):
        raise FileRefused(f"the final test's B-arm and C2 runs are on the frozen pack {pinned} only, not {off}")


def _one_pack(heads: Sequence[Mapping[str, Any]]) -> None:
    """Every B-arm and C2 run of one context on one pack (plan §4, §6; brief §6: C2 runs B2's pack)."""
    packs = sorted({h["pack"]["key"] for h in heads if h["run"]["what"] != "a3-rerun"})
    if len(packs) > 1:
        raise FileRefused(f"the B-arm and C2 runs are on more than one pack {packs}: an iteration reads one pack")


def _check_what(name: str, head: Mapping[str, Any]) -> None:
    """A run's kind matches its arm and pack (delta 1, TD3): the context is read from ``run.what``."""
    what, arm, a3_pack = head["run"]["what"], head["arm"], head["pack"]["key"] == A3_PACK
    ok = {"b-arms": arm in B_ARMS and not a3_pack, "a3-rerun": arm == A3_RERUN and a3_pack, "c2": arm in HOSTED}
    if not ok[what]:
        raise FileRefused(f"{name}: a {what} run can't be arm {arm} on pack {head['pack']['key']}")


def _check_prompts(
    name: str, head: Mapping[str, Any], samples: Sequence[Mapping[str, Any]], inst: Instrument,
    test_ids: Sequence[str] | None,
) -> int:  # fmt: skip
    """A run sampled the prompts the frozen choice names (``runcell.choose_prompts``; delta 1, AD1, WD5), each once at
    the instrument's sample seed (delta 2, SA1); returns how many of them it hasn't sampled yet (delta 2, SA2)."""
    run = head["run"]
    if run["split"] == "test":
        if test_ids is None:
            raise FileRefused(f"{name}: a test run is scored with the sealed test prompts' file")
        expected = list(test_ids)
    else:
        pool = prompts.tuning_pool()  # outside the try: a fault in stage 1's pool isn't this file's (delta 3, TF2)
        try:
            expected = prompts.run_ids(run["what"], run["iteration"], inst, pool)
        except ValueError as exc:  # its kind or iteration names no slice: the file's fault, refused (delta 2, TE1)
            raise FileRefused(f"{name}: {exc}") from exc
    if head["prompts"].get("ids") != expected:
        raise FileRefused(f"{name}: its header's prompts aren't the ones a {run['what']} {run['split']} run samples")
    seeds = sorted({s["key"]["seed"] for s in samples} - {inst.seeds["sample"]})
    if seeds:
        raise FileRefused(f"{name}: samples at seeds {seeds[:3]}, not the instrument's {inst.seeds['sample']}")
    stray = sorted({s["key"]["prompt_id"] for s in samples} - set(expected))
    if stray:
        raise FileRefused(f"{name}: samples of prompts its run doesn't sample {stray[:3]}")
    return len(set(expected) - {s["key"]["prompt_id"] for s in samples})


def _check_file(
    path: Path, head: Mapping[str, Any], samples: Sequence[Mapping[str, Any]], inst: Instrument,
    against: _Against,
) -> tuple[bool, int]:  # fmt: skip
    """One run file against the tree and the frozen choice: whether it drifted (refused unless rescoring), and how
    many of its prompts it is missing."""
    _check_what(path.name, head)
    missing = _check_prompts(path.name, head, samples, inst, against.test_ids)
    if head["frozen"] != against.frozen:
        raise FileRefused(f"{path.name} was run on other frozen files than this tree's")
    drifted = provenance.drift(head, against.now)
    if drifted and not against.rescore:
        raise FileRefused(f"{path.name} was run on another tree ({drifted}); rescore on this one only on purpose")
    return bool(drifted), missing


def load(
    paths: Iterable[Path],
    meta: Mapping[str, Mapping[str, Any]],
    inst: Instrument,
    frozen: Mapping[str, Any],
    now: Mapping[str, Any],
    *,
    rescore: bool,
    test_ids: Sequence[str] | None,
) -> tuple[list[Outcome], Context]:
    """Every sample of one run set, re-derived; refused unless each run's frozen files are this tree's."""
    read = [(p, *read_run(p)) for p in paths]  # a list, so a file passed twice is read twice and refused below
    heads = [h for _, h, _ in read]
    arms_yaml = protocol.load_arms()
    _one_file_per_cell(read, arms_yaml["engine"]["models"], inst.final_test["c2_model"])
    against = _Against(test_ids, frozen, now, rescore)
    moved, incomplete = [], []
    for path, head, samples in read:
        drifted, missing = _check_file(path, head, samples, inst, against)
        moved += [path.name] if drifted else []
        incomplete += [(path.name, head["run"]["what"], missing)] if missing else []
    split, iteration = _context(heads)
    _one_pack(heads)
    _pinned_pack(heads, inst.final_test["pack_sha256"])
    packs, out = outcomes.packs_by_hash(inst), {}
    for path, head, samples in read:
        for rec in samples:
            pid = rec["key"]["prompt_id"]
            if pid not in meta:
                raise FileRefused(f"{path.name}: no prompt {pid!r} in the prompts read (a test run needs its file)")
            o = outcomes.outcome(rec, head, meta[pid], packs=packs, inst=inst, arms_yaml=arms_yaml)
            if o.key in out:
                raise FileRefused(f"{o.key} appears in two run files")
            out[o.key] = o
    replay = {
        SampleKey(**rec["key"]): rec["attempts"]
        for _, head, samples in read
        if head["run"]["what"] == "a3-rerun" and head["run"]["split"] == "dev"
        for rec in samples
    }
    ctx = Context(split, iteration, tuple(sorted(moved)), tuple(sorted(incomplete)), replay)
    return [out[k] for k in sorted(out)], ctx
