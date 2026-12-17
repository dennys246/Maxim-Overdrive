"""Which stage 1c R&D steps' labels have closed (``closed.yaml``, ``specgen1c-closed`` v1; brief §7; O189).
Throwaway spike code, never imported by ``src/``.

A step's arms enter the evolution panel only after its labels close (brief §7), so the owner never sees a step's
objects before labelling them blind. A step closes by this record, which the scorer writes (``scorer --close``) only
when the step's runs it reads are complete and every C1 candidate in them carries an owner label in its batch's set
(closing before a batch runs ends the step there: the runner refuses it after). Then:

- the runner refuses a batch of a closed step (``check_open``): no batch after the panel was seen;
- the panel page admits only closed steps' arms, B3's column included (O189 (2)): no panel before the labels.

Steps close in stage order (``draws.R_AND_D``: P, then T1, ...), each once, naming the label sets it closed on.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import draws, labels
from specgen1c.instrument import HERE

CLOSED = HERE / "closed.yaml"
FORMAT, VERSION = "specgen1c-closed", 1
_HEAD = (
    "# Stage 1c's closed R&D steps (brief §7; O189): written by `scorer --close`, never by hand. A closed step's\n"
    "# batches are refused by the runner, and only closed steps' arms enter the evolution panel.\n"
)


@dataclass(frozen=True)
class Closed:
    steps: Mapping[str, tuple[str, ...]]  # each closed step's label sets, in stage order

    def is_closed(self, step: str) -> bool:
        return step in self.steps


def _sets(step: str, sets: object, what: str) -> tuple[str, ...]:
    if not (isinstance(sets, list) and sets and all(isinstance(s, str) for s in sets)):
        raise FileRefused(f"{what}: step {step}'s sets are a list of label set names")
    for s in sets:
        b = labels.set_batch(s)
        if b is None or b[0] != step:
            raise FileRefused(f"{what}: set {s} isn't a batch of step {step}")
    if sorted(set(sets)) != sets:
        raise FileRefused(f"{what}: step {step}'s sets are distinct, in batch order")
    return tuple(sets)


def read_closed(path: Path | None = None) -> Closed:
    path = CLOSED if path is None else path  # read at the call, so a test's record stands in for the tree's
    raw, what = read_yaml_mapping(path), path.name
    exact_keys(raw, {"format", "version", "steps"}, what)
    if raw["format"] != FORMAT:
        raise FileRefused(f"{what}: format {raw['format']!r} isn't {FORMAT!r}")
    version(raw, VERSION, what)
    steps = raw["steps"]
    if not isinstance(steps, dict):
        raise FileRefused(f"{what}: steps is a mapping of each closed step to its label sets")
    order = list(steps)
    if order != list(draws.R_AND_D[: len(order)]):
        raise FileRefused(
            f"{what}: steps close in stage order {list(draws.R_AND_D)}, from the first; these are {order}"
        )
    return Closed({step: _sets(step, sets, what) for step, sets in steps.items()})


def text(c: Closed) -> str:
    """The record as written: the header, then one line per closed step, in stage order."""
    rows = "".join(f"  {step}: [{', '.join(sets)}]\n" for step, sets in c.steps.items())
    return _HEAD + f"format: {FORMAT}\nversion: {VERSION}\nsteps:{' {}' if not c.steps else ''}\n" + rows


def close(c: Closed, step: str, sets: Sequence[str]) -> Closed:
    """``c`` with ``step`` closed on ``sets``: the next step in stage order, never one closed already."""
    if c.is_closed(step):
        raise FileRefused(f"step {step}'s labels closed already, on {list(c.steps[step])}")
    following = draws.R_AND_D[len(c.steps)] if len(c.steps) < len(draws.R_AND_D) else None
    if step != following:
        raise FileRefused(f"steps close in stage order: the next to close is {following}, not {step}")
    return Closed({**c.steps, step: _sets(step, sorted(sets), "the sets closed on")})


def write_closed(c: Closed, path: Path | None = None) -> None:
    """Written whole beside the record, then moved over it: a failed write leaves the old record."""
    path = CLOSED if path is None else path
    tmp = path.with_suffix(".yaml.tmp")
    tmp.write_text(text(c), encoding="utf-8")
    tmp.replace(path)


def check_open(step: str, c: Closed | None = None) -> None:
    """The runner's check: a closed step takes no more batches (O189 (1))."""
    if (read_closed() if c is None else c).is_closed(step):
        raise FileRefused(f"step {step}'s labels closed (closed.yaml, O189): it takes no more batches")
