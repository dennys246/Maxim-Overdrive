"""Which stage 1c R&D steps' labels have closed (``state/closed.yaml``, ``specgen1c-closed`` v1). Throwaway spike
code, never imported by ``src/``.

The rule is O189's, stated there: a step closes by this record, which ``scorer --close`` writes, and then no batch of
it runs, no set of it but those it closed on is drawn, labelled or scored, and its arms may enter the panel. This
module reads and writes the record and holds those checks for the runner, the scorer and the label page.

The record is state, not instrument: it lives in ``state/``, outside the spike tree's digest (``spike_tree`` hashes the
package's root and ``packs/``), so closing a step moves no run's provenance.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import draws, labels
from specgen1c.instrument import HERE

CLOSED_IN_TREE = Path("state") / "closed.yaml"  # beside the code, outside the digest
CLOSED = HERE / CLOSED_IN_TREE
FORMAT, VERSION = "specgen1c-closed", 1
_HEAD = "# Stage 1c's closed R&D steps: written by `scorer --close`, never by hand. The rule is O189's.\n"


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
    if not path.is_file():
        raise FileRefused(f"{path} is missing: the closed record is committed, `steps: {{}}` until a step closes")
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


def check_open(step: str) -> None:
    """The runner's check: a closed step takes no more batches (O189)."""
    if read_closed().is_closed(step):
        raise FileRefused(f"step {step}'s labels closed (state/closed.yaml, O189): it takes no more batches")


def check_sets(sets: Iterable[str]) -> None:
    """The scorer's and the label page's: no set of a closed step but those it closed on (O189). A batch that ran but
    wasn't closed on was never labelled blind of the panel, so it is never drawn, labelled or scored."""
    c = read_closed()
    for s in sorted(sets):
        b = labels.set_batch(s)
        if b is not None and c.is_closed(b[0]) and s not in c.steps[b[0]]:
            raise FileRefused(
                f"set {s}: step {b[0]} closed on {list(c.steps[b[0]])} (O189), so its other batches are never "
                "labelled or scored: the panel may have been seen"
            )
