"""Stage 1b's labelling sets (plan §4, §5), drawn from seeded generators the instrument fixes, then blinded.

- **Iteration k, k even (40):** for each model that ran and each of B0 to B3 and the A3 rerun, four samples from the
  slice's prompts, drawn from that cell's C1 candidates (the A3 rerun's: C0 candidates), each cell with a generator
  of its own (seed 2000 + k and the cell's name), each drawn sample weighted by its cell's candidates over four. A
  cell with fewer than four gives what it has, and the shortfall is reported.
- **The final test:** every C1 candidate of B0 to B3 on both models; each of their M1 passes that carries a step 5
  fault with probability 0.25, each sample's coin from seed 3000 and its own key, weighted 4; every C0 candidate of
  the A3 rerun; every C1 candidate of C2. The only pre-registered cut drops S's B-arm items, decided before any test
  label is drawn (plan §5).
- **Blinding:** ids ``r001``... in an order from ``default_rng(4000 + k)`` (k = 0 at the final test); the key that maps
  an id to its sample is written apart from the sheet.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import protocol  # stage 1's, read-only

from maxim_overdrive.data import materials
from simcore.core.scene import Box, Cylinder
from specgen1b import labels, stats
from specgen1b.arms import A3_RERUN, B_ARMS, HOSTED
from specgen1b.instrument import Instrument
from specgen1b.outcomes import Outcome
from specgen1b.strict import write_jsonl

MODELS = ("S", "R")
CELL_ARMS = (*B_ARMS, A3_RERUN)


@dataclass(frozen=True)
class Item:
    outcome: Outcome
    drawn_as: str
    weight: float


def _cells(outcomes: Sequence[Outcome]) -> dict[tuple[str, str], list[Outcome]]:
    cells: dict[tuple[str, str], list[Outcome]] = {}
    for o in sorted(outcomes, key=lambda o: o.key):
        cells.setdefault((o.key.model, o.key.arm), []).append(o)
    return cells


def iteration_items(
    outcomes: Sequence[Outcome], k: int, slice_ids: Sequence[str], inst: Instrument
) -> tuple[list[Item], dict[str, int]]:
    """Iteration k's 40, and each cell's shortfall below four."""
    if k % 2:
        raise ValueError(f"labels come on even iterations only (plan §4), not {k}")
    want, chosen, short = inst.sizes["labels_per_cell"], [], {}
    cells = _cells([o for o in outcomes if o.key.prompt_id in set(slice_ids)])
    for model in MODELS:
        for arm in CELL_ARMS:
            if (model, arm) not in cells:  # a cell with no run in the slice is short by all of it (delta 1, DD4)
                short[f"{model}/{arm}"] = want
                continue
            is_a3 = arm == A3_RERUN
            pool = [o for o in cells[(model, arm)] if (o.c0_candidate if is_a3 else o.c1_candidate)]
            rng = stats.rng_for(inst.seeds["iteration_labels"] + k, f"{model}/{arm}")  # the cell's own (DB3)
            picked = rng.permutation(len(pool))[:want].tolist()
            weight = len(pool) / len(picked) if picked else 0.0  # each candidate's inverse chance of being drawn
            chosen += [Item(pool[i], "c0" if is_a3 else "c1", weight) for i in sorted(picked)]
            if len(pool) < want:
                short[f"{model}/{arm}"] = want - len(pool)
    return chosen, short


def test_items(outcomes: Sequence[Outcome], inst: Instrument, *, cut_s: bool) -> list[Item]:
    """Each fault sample's coin is its own, from the seed and its key (DB3), so no draw depends on which other
    samples, models or files were passed, or on whether S is cut."""
    p = inst.sizes["test_fault_sample"]
    chosen: list[Item] = []
    for o in sorted(outcomes, key=lambda o: o.key):
        b_arm = o.key.arm in B_ARMS
        if b_arm and o.m1_pass and o.step5_faults:
            if _coin(inst, o) < p:
                chosen.append(Item(o, "fault_sample", 1 / p))
        elif (b_arm or o.key.arm in HOSTED) and o.c1_candidate:
            chosen.append(Item(o, "c1", 1.0))
        elif o.key.arm == A3_RERUN and o.c0_candidate:
            chosen.append(Item(o, "c0", 1.0))
    return [it for it in chosen if not (cut_s and it.outcome.key.model == "S" and it.outcome.key.arm in B_ARMS)]


def _coin(inst: Instrument, o: Outcome) -> float:
    k = o.key
    return float(
        stats.rng_for(inst.seeds["test_labels"], f"{k.pack}/{k.model}/{k.arm}/{k.prompt_id}/{k.seed}").random()
    )


def page_prims(o: Outcome) -> list[dict[str, Any]]:
    """A sample's scored primitives as the labelling page draws them (stage 1's ``labelling/tools/export.py`` form):
    shape, material and colour only, nothing from the key."""
    prims = None if o.spec is None else protocol.authored(o.spec)
    if not prims:
        raise ValueError(f"{o.key} has no primitives to draw: only a sample passing M1 is labelled")
    table = materials()
    out: list[dict[str, Any]] = []
    for p in prims:
        rgb = list(table[p.material].color_rgb) if p.material in table else [255, 0, 255]
        if isinstance(p, Box):
            out.append({"t": "box", "min": list(p.min_m), "max": list(p.max_m), "mat": p.material, "rgb": rgb})
        else:
            assert isinstance(p, Cylinder)
            out.append(
                {"t": "cyl", "c": list(p.center_xy_m), "r": p.radius_m, "z": list(p.z_m), "mat": p.material, "rgb": rgb}
            )
    return out


def blind(items: Sequence[Item], seed: int) -> list[tuple[str, Item]]:
    order = np.random.default_rng(seed).permutation(len(items)).tolist()
    return [(f"r{rank + 1:03d}", items[i]) for rank, i in enumerate(order)]


def write_set(
    out_dir: Path,
    label_set: str,
    blinded: Sequence[tuple[str, Item]],
    texts: Mapping[str, str],
    shapes_of: Callable[[Outcome], list[dict[str, Any]]],
    *,
    cut: list[str],
) -> None:
    """The sheet and the page's items beside it, the key under ``key/``; never over an existing sheet."""
    sheet, key_path = out_dir / "sheet.jsonl", out_dir / "key" / "key.jsonl"
    for existing in (sheet, key_path):
        if existing.exists():
            raise FileExistsError(f"{existing} exists; label it, or move it aside to draw a new set")
    key_path.parent.mkdir(parents=True, exist_ok=True)
    rows = [{"id": i, "prompt": texts[it.outcome.key.prompt_id]} for i, it in blinded]
    write_jsonl(sheet, labels.sheet_rows(label_set, rows))
    write_jsonl(
        key_path,
        [
            labels.header(labels.KEY, label_set, cut=cut),
            *({"id": i, **it.outcome.key.record(), "drawn_as": it.drawn_as, "weight": it.weight} for i, it in blinded),
        ],
    )
    page_items = [
        {"id": i, "prompt": texts[it.outcome.key.prompt_id], "prims": shapes_of(it.outcome)} for i, it in blinded
    ]
    write_jsonl(out_dir / "items.jsonl", [labels.header("specgen1b-items", label_set), *page_items])
