"""Which run files one scoring reads, and that they form one run set (build round 1, DB1, WB1, X4; DB2, X5).

A scoring reads one context: iteration k's tuning runs with the dev A3 rerun, or the final test's runs (B arms, C2
and the test A3 rerun), or the A3 rerun alone. A file of another split or iteration, or two packs in one (model, arm)
cell, is refused, so no number mixes iterations or packs. Each file's record of the tree outside the freezes is held
to the tree scoring on (``provenance.drift``); a moved tree is refused unless the scoring asks to rescore on it, and
then the output names every file that moved.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import outcomes, provenance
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


def _one_pack_per_cell(heads: Sequence[Mapping[str, Any]]) -> None:
    packs: dict[tuple[str, str], set[str]] = {}
    for h in heads:
        packs.setdefault((h["model"]["id"], h["arm"]), set()).add(h["pack"]["key"])
    mixed = {f"{m}/{a}": sorted(p) for (m, a), p in packs.items() if len(p) > 1}
    if mixed:
        raise FileRefused(f"cells with more than one pack {mixed}: an iteration reads one pack")


def load(
    paths: Iterable[Path],
    meta: Mapping[str, Mapping[str, Any]],
    inst: Instrument,
    frozen: Mapping[str, Any],
    now: Mapping[str, Any],
    *,
    rescore: bool,
) -> tuple[list[Outcome], Context]:
    """Every sample of one run set, re-derived; refused unless each run's frozen files are this tree's."""
    read = [(p, *read_run(p)) for p in paths]  # a list, so a file passed twice is read twice and refused below
    heads = [h for _, h, _ in read]
    moved = []
    for path, head, _ in read:
        if head["frozen"] != frozen:
            raise FileRefused(f"{path.name} was run on other frozen files than this tree's")
        drifted = provenance.drift(head, now)
        if drifted and not rescore:
            raise FileRefused(f"{path.name} was run on another tree ({drifted}); rescore on this one only on purpose")
        moved += [path.name] if drifted else []
    split, iteration = _context(heads)
    _one_pack_per_cell(heads)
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
