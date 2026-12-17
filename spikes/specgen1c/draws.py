"""Which dev prompts a stage 1c run samples (brief §7; plan step 5): the evolution panel's and a step's batch b.

- **The panel** (``specgen1c-panel`` v1, ``panel.yaml``): the owner's prompts (O185, O186), then prompts drawn with
  ``numpy.random.default_rng(panel seed)``, first one for each possible stratum the owner's leave empty, then the
  rest in the draw's order, until the panel holds its size. Chosen once before step P; the file records the draw,
  and its reader redraws it, so it can't be edited by hand.
- **Batch b of a step** (b from 1 to the instrument's ``max_batches``; O187): a step's batches are consecutive
  slices of one shuffle of the dev pool less the panel's prompts, so no prompt repeats within a pass. A pass holds as
  many whole batches as the pool allows; the next pass reshuffles with ``default_rng(batch seed + 10 i + p)`` (step i,
  P being 1; pass p from 0) and samples at base seed ``sample seed + p``, so a prompt drawn again is a new sample.

Both draw only from stage 1's four possible strata, as stage 1b's slices did (``prompts.slice_ids``): a prompt of the
`impossible` stratum makes no object to label or to show, and the final test holds none (O187, brief §7).
Prompt ids are listed in the pool's file order.
"""

from __future__ import annotations

import functools
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from specgen1b import prompts
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c.instrument import HERE, Instrument, load_instrument

PANEL = HERE / "panel.yaml"
PANEL_FORMAT, PANEL_VERSION = "specgen1c-panel", 1
Pool = Sequence[Mapping[str, Any]]
R_AND_D = (
    "P",
    "T1",
    "T2",
    "T3",
    "T4",
)  # the steps a batch belongs to, in order: step i of the shuffle seed is 1 + index


@dataclass(frozen=True)
class Batch:
    """A step's batch b: its prompt ids in the pool's order, its pass, and the base seed its samples run at."""

    ids: list[str]
    pass_: int
    seed: int


def _possible(pool: Pool) -> list[Mapping[str, Any]]:
    return [p for p in pool if p["stratum"] in prompts.POSSIBLE]


def draw_panel(inst: Instrument, pool: Pool) -> list[str]:
    """The panel's prompt ids, in the pool's order: the owner's, one per stratum they leave empty, then the rest."""
    possible = _possible(pool)
    by_id = {p["id"]: p for p in possible}
    unknown = [o for o in inst.panel_owner if o not in by_id]
    if unknown:
        raise FileRefused(f"the panel's owner prompts {unknown} aren't possible-stratum dev prompts")
    chosen = list(inst.panel_owner)
    rest = [possible[i] for i in np.random.default_rng(inst.panel_seed).permutation(len(possible)).tolist()]
    rest = [p for p in rest if p["id"] not in chosen]
    for stratum in prompts.POSSIBLE:
        if not any(by_id[c]["stratum"] == stratum for c in chosen):
            pick = next((p["id"] for p in rest if p["stratum"] == stratum), None)
            if pick is None:
                raise FileRefused(f"the panel holds a {stratum} prompt, and the pool has none left to draw")
            chosen.append(pick)
    chosen += [p["id"] for p in rest if p["id"] not in chosen][: inst.panel_prompts - len(chosen)]
    if len(chosen) != inst.panel_prompts:
        raise FileRefused(f"the panel needs {inst.panel_prompts} prompts; the strata leave {len(chosen)}")
    order = {p["id"]: i for i, p in enumerate(pool)}
    return sorted(chosen, key=order.__getitem__)


def batch(step: str, b: int, inst: Instrument, pool: Pool, panel: Sequence[str]) -> Batch:
    """Step ``step``'s batch ``b``: a slice of its pass's shuffle, disjoint from the pass's other batches (O187)."""
    if step not in R_AND_D:
        raise ValueError(f"a batch belongs to an R&D step, one of {list(R_AND_D)}, not {step!r}")
    if not 1 <= b <= inst.max_batches:
        raise ValueError(f"a step's batches are 1 to {inst.max_batches} (brief §7), not {b}")
    left = [p["id"] for p in _possible(pool) if p["id"] not in set(panel)]
    per_pass = len(left) // inst.batch_prompts
    if per_pass < 1:
        raise ValueError(f"the pool leaves {len(left)} prompts, fewer than one batch of {inst.batch_prompts}")
    p, j = divmod(b - 1, per_pass)
    order = np.random.default_rng(inst.batch_seed + 10 * (1 + R_AND_D.index(step)) + p).permutation(len(left))
    chosen = set(order[j * inst.batch_prompts : (j + 1) * inst.batch_prompts].tolist())
    return Batch([pid for i, pid in enumerate(left) if i in chosen], p, inst.sample_seed + p)


def panel_record(inst: Instrument, pool: Pool) -> dict[str, Any]:
    """What ``panel.yaml`` holds: the draw and the seeds each prompt runs at. Not the instrument's hash: the panel
    is fixed for all of stage 1c's runs, while a step may freeze another instrument whose panel rules are the same."""
    return {
        "format": PANEL_FORMAT,
        "version": PANEL_VERSION,
        "owner": list(inst.panel_owner),
        "prompts": draw_panel(inst, pool),
        "seeds": list(inst.panel_seeds),
    }


def read_panel(path: Path, inst: Instrument, pool: Pool) -> list[str]:
    """The panel's prompt ids, refused unless the file is this format's and its draw is the instrument's own."""
    raw = read_yaml_mapping(path)
    exact_keys(raw, {"format", "version", "owner", "prompts", "seeds"}, path.name)
    if raw["format"] != PANEL_FORMAT:
        raise FileRefused(f"{path.name}: format {raw['format']!r} isn't {PANEL_FORMAT!r}")
    version(raw, PANEL_VERSION, path.name)
    if json.dumps(raw, sort_keys=True) != json.dumps(panel_record(inst, pool), sort_keys=True):  # false isn't 0 (TD-6)
        raise FileRefused(f"{path.name} isn't the panel this instrument draws from this pool: redraw it, on purpose")
    return list(raw["prompts"])


@functools.cache
def load_panel() -> tuple[str, ...]:
    return tuple(read_panel(PANEL, load_instrument(), prompts.tuning_pool()))
