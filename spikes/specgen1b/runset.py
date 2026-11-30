"""Which run files one scoring reads, and that they form one run set (build round 1, DB1, WB1, X4; DB2, X5).

A scoring reads one context: iteration k's tuning runs with the dev A3 rerun, or the final test's runs (B arms, C2
and the test A3 rerun), or the A3 rerun alone. A file of another split or iteration, a second pack among the B-arm and
C2 runs, a run whose kind doesn't match its arm, or a run of other prompts than its kind samples is refused, so no
number mixes iterations, packs or populations. Each file's record of the tree outside the freezes is held
to the tree scoring on (``provenance.drift``); a moved tree is refused unless the scoring asks to rescore on it, and
then the output names every file that moved.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import outcomes, prompts, provenance
from specgen1b.arms import A3_PACK, A3_RERUN, B_ARMS, HOSTED
from specgen1b.instrument import Instrument
from specgen1b.outcomes import Outcome
from specgen1b.records import read_run
from specgen1b.strict import FileRefused

A3_SPLIT_FOR = {"tuning": "dev", "test": "test"}  # the A3 rerun read beside each B-arm split


@dataclass(frozen=True)
class Context:
    split: str  # tuning, dev (the A3 rerun alone) or test
    iteration: int | None
    moved: tuple[str, ...]  # files whose recorded tree differs from the one scored on (only with rescore)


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
) -> None:  # fmt: skip
    """A run sampled the prompts the frozen choice names (``runcell.choose_prompts``; delta 1, AD1, WD5)."""
    run = head["run"]
    if run["split"] == "test":
        if test_ids is None:
            raise FileRefused(f"{name}: a test run is scored with the sealed test prompts' file")
        expected = list(test_ids)
    else:
        expected = prompts.run_ids(run["what"], run["iteration"], inst, prompts.tuning_pool())
    if head["prompts"].get("ids") != expected:
        raise FileRefused(f"{name}: its header's prompts aren't the ones a {run['what']} {run['split']} run samples")
    stray = sorted({s["key"]["prompt_id"] for s in samples} - set(expected))
    if stray:
        raise FileRefused(f"{name}: samples of prompts its run doesn't sample {stray[:3]}")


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
    moved = []
    for path, head, samples in read:
        _check_what(path.name, head)
        _check_prompts(path.name, head, samples, inst, test_ids)
        if head["frozen"] != frozen:
            raise FileRefused(f"{path.name} was run on other frozen files than this tree's")
        drifted = provenance.drift(head, now)
        if drifted and not rescore:
            raise FileRefused(f"{path.name} was run on another tree ({drifted}); rescore on this one only on purpose")
        moved += [path.name] if drifted else []
    split, iteration = _context(heads)
    _one_pack(heads)
    arms_yaml, packs, out = protocol.load_arms(), outcomes.packs_by_hash(inst), {}
    for path, head, samples in read:
        for rec in samples:
            pid = rec["key"]["prompt_id"]
            if pid not in meta:
                raise FileRefused(f"{path.name}: no prompt {pid!r} in the prompts read (a test run needs its file)")
            o = outcomes.outcome(rec, head, meta[pid], packs=packs, inst=inst, arms_yaml=arms_yaml)
            if o.key in out:
                raise FileRefused(f"{o.key} appears in two run files")
            out[o.key] = o
    return [out[k] for k in sorted(out)], Context(split, iteration, tuple(sorted(moved)))
