"""Which stage 1c R&D steps' labels have closed (``state/closed.yaml``, ``specgen1c-closed`` v2). Throwaway spike
code, never imported by ``src/``.

The rule is O189's, stated there. This module reads and writes the record and holds its checks: the runner's
(``check_open``), the scorer's (``check_runs``, ``check_labels``, ``check_unlabelled``), the label page's
(``check_unlabelled``); the panel page reads it itself (``panelpage.columns``). The record is evidence, not a name:
per closed step, the digests of the pipelines it closed on, and per set the digest of its blind draw and of its labels
file, so a set drawn again, labelled again or drawn from other runs is told apart from the one that closed (review 5p,
delta D1).

The record is state, not instrument: it lives in ``state/``, outside the spike tree's digest (``spike_tree`` hashes the
package's root and ``packs/``), so closing a step moves no run's provenance.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import draws, labels
from specgen1c.instrument import HERE

CLOSED_IN_TREE = Path("state") / "closed.yaml"  # beside the code, outside the digest
TREE = HERE / CLOSED_IN_TREE  # the committed record
CLOSED = TREE  # the record this process reads: the tree's, or one that closes more (check_no_weaker)
FORMAT, VERSION = "specgen1c-closed", 2  # v2: the evidence a step closed on (review 5p, delta D1)
_HEAD = "# Stage 1c's closed R&D steps: written by `scorer --close`, never by hand. The rule is O189's.\n"
PIPELINE = re.compile(r"sha256/c14n-1:[0-9a-f]{64}")  # a pipeline's digest (records.pipeline)


@dataclass(frozen=True)
class Seal:
    draw: str  # the set's blind draw (labels.Key.draw)
    labels: str  # the SHA-256 of its labels file, as ``sha256:<hex>``


@dataclass(frozen=True)
class Step:
    pipelines: tuple[str, ...]  # the digests of the pipelines it closed on, sorted
    sets: Mapping[str, Seal]  # each set it closed on, in batch order


@dataclass(frozen=True)
class Closed:
    steps: Mapping[str, Step]  # each closed step, in stage order

    def is_closed(self, step: str) -> bool:
        return step in self.steps


def labels_digest(path: Path) -> str:
    """A labels file's digest, as the record holds it."""
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _pipelines(step: str, raw: object, what: str) -> tuple[str, ...]:
    if not (isinstance(raw, list) and raw and all(isinstance(p, str) and PIPELINE.fullmatch(p) for p in raw)):
        raise FileRefused(f"{what}: step {step}'s pipelines are a list of pipeline digests")
    names = [str(p) for p in raw]
    if sorted(set(names)) != names:
        raise FileRefused(f"{what}: step {step}'s pipelines are distinct and sorted")
    return tuple(names)


def _seal(name: str, raw: object, what: str) -> Seal:
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: set {name} holds its draw and labels digests")
    exact_keys(raw, {"draw", "labels"}, f"{what}: set {name}")
    if not all(isinstance(raw[k], str) and labels.DRAW.fullmatch(raw[k]) for k in ("draw", "labels")):
        raise FileRefused(f"{what}: set {name}'s draw and labels are sha256:<hex> digests")
    return Seal(raw["draw"], raw["labels"])


def _sets(step: str, raw: object, what: str) -> dict[str, Seal]:
    if not (isinstance(raw, dict) and raw):
        raise FileRefused(f"{what}: step {step}'s sets are a mapping of each label set to its seal")
    for s in raw:
        b = labels.set_batch(s) if isinstance(s, str) else None
        if b is None or b[0] != step:
            raise FileRefused(f"{what}: set {s} isn't a batch of step {step}")
    if sorted(raw) != list(raw):
        raise FileRefused(f"{what}: step {step}'s sets are in batch order")
    return {s: _seal(s, v, what) for s, v in raw.items()}


def _step(step: str, raw: object, what: str) -> Step:
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: step {step} holds its pipelines and sets")
    exact_keys(raw, {"pipelines", "sets"}, f"{what}: step {step}")
    return Step(_pipelines(step, raw["pipelines"], what), _sets(step, raw["sets"], what))


def read_closed(path: Path | None = None) -> Closed:
    path = CLOSED if path is None else path  # read at the call, so a test's record stands in for the tree's
    if not path.is_file():
        raise FileRefused(f"{path} is missing: the closed record is committed, `steps: {{}}` until a step closes")
    raw, what = read_yaml_mapping(path), path.name
    exact_keys(raw, {"format", "version", "steps"}, what)
    if raw["format"] != FORMAT:
        raise FileRefused(f"{what}: format {raw['format']!r} isn't {FORMAT!r}")
    version(raw, VERSION, what)
    steps = raw["steps"]
    if not isinstance(steps, dict):
        raise FileRefused(f"{what}: steps is a mapping of each closed step to what it closed on")
    order = list(steps)
    if order != list(draws.R_AND_D[: len(order)]):
        raise FileRefused(
            f"{what}: steps close in stage order {list(draws.R_AND_D)}, from the first; these are {order}"
        )
    return Closed({step: _step(step, v, what) for step, v in steps.items()})


def text(c: Closed) -> str:
    """The record as written: the header, then each closed step's pipelines and sets, in stage order."""
    out = [_HEAD, f"format: {FORMAT}\nversion: {VERSION}\nsteps:{' {}' if not c.steps else ''}\n"]
    for step, st in c.steps.items():
        out.append(f"  {step}:\n    pipelines: [{', '.join(json.dumps(p) for p in st.pipelines)}]\n    sets:\n")
        out += [
            f"      {s}: {{draw: {json.dumps(v.draw)}, labels: {json.dumps(v.labels)}}}\n" for s, v in st.sets.items()
        ]
    return "".join(out)


def close(c: Closed, step: str, pipelines: Iterable[str], sets: Mapping[str, Seal]) -> Closed:
    """``c`` with ``step`` closed on ``pipelines`` and ``sets``: the next step in stage order, never one closed
    already."""
    if c.is_closed(step):
        raise FileRefused(f"step {step}'s labels closed already, on {list(c.steps[step].sets)}")
    following = draws.R_AND_D[len(c.steps)] if len(c.steps) < len(draws.R_AND_D) else None
    if step != following:
        raise FileRefused(f"steps close in stage order: the next to close is {following}, not {step}")
    what = "the step closed"
    seals = {s: _seal(s, {"draw": v.draw, "labels": v.labels}, what) for s, v in sorted(sets.items())}
    st = Step(_pipelines(step, sorted(set(pipelines)), what), _sets(step, {s: vars(v) for s, v in seals.items()}, what))
    return Closed({**c.steps, step: st})


def write_closed(c: Closed, path: Path | None = None) -> None:
    """Written whole beside the record, then moved over it: a failed write leaves the old record."""
    path = CLOSED if path is None else path
    tmp = path.with_suffix(".yaml.tmp")
    tmp.write_text(text(c), encoding="utf-8")
    tmp.replace(path)


def check_no_weaker(path: Path) -> None:
    """A record other than the tree's is read only if it keeps every step the tree's closed, as it closed: it may close
    more, never less, so naming one never switches a guard off (review 5p, delta 2 S1)."""
    given, tree = read_closed(path), read_closed(TREE)
    for step, st in tree.steps.items():
        if given.steps.get(step) != st:
            raise FileRefused(f"{path}: the tree's record closed step {step} and this one doesn't, as it did (O189)")


def check_open(step: str) -> None:
    """The runner's: a closed step takes no more batches (O189)."""
    if read_closed().is_closed(step):
        raise FileRefused(f"step {step}'s labels closed (state/closed.yaml, O189): it takes no more batches")


def check_runs(step: str, batches: Iterable[int], pipelines: Iterable[str]) -> None:
    """The scorer's, on a closed step's batch runs: only the batches and pipelines it closed on (O189)."""
    st = read_closed().steps.get(step)
    if st is None:
        return
    for b in sorted(set(batches)):
        if labels.set_name(step, b) not in st.sets:
            raise FileRefused(f"batch {b}: step {step} closed on {list(st.sets)} (O189), so no other batch is scored")
    for p in sorted(set(pipelines) - set(st.pipelines)):
        raise FileRefused(f"pipeline {p}: step {step} closed without it (O189), so its runs of the step aren't scored")


def check_labels(label_set: str, draw: str, labels_sha: str) -> None:
    """The scorer's: a closed step's set is read only as it closed, the same draw and the same labels (O189)."""
    b = labels.set_batch(label_set)
    st = None if b is None else read_closed().steps.get(b[0])
    if b is not None and st is not None and st.sets.get(label_set) != Seal(draw, labels_sha):
        raise FileRefused(f"set {label_set}: not the draw and labels step {b[0]} closed on (O189)")


def check_unlabelled(label_set: str) -> None:
    """The draw's and the label page's: a closed step's labels are done, so none of its sets is drawn or labelled."""
    b = labels.set_batch(label_set)
    if b is not None and read_closed().is_closed(b[0]):
        raise FileRefused(f"set {label_set}: step {b[0]}'s labels closed (O189): nothing of it is drawn or labelled")
