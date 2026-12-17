"""Stage 1c's R&D instrument (``instrument.yaml``, ``specgen1c-instrument`` v1; brief §7, §9; plan step 5): the seeds,
sizes and panel rules, read strictly. A run's header holds the file's SHA-256 (``runset``), so an edit is another
instrument, never a silent change to a step's draws."""

from __future__ import annotations

import functools
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c.seeds import BASE_SEEDS

HERE = Path(__file__).resolve().parent
INSTRUMENT = HERE / "instrument.yaml"
FORMAT, VERSION = "specgen1c-instrument", 1


@dataclass(frozen=True)
class Instrument:
    sample_seed: int
    batch_seed: int
    panel_seed: int
    batch_prompts: int
    first_batch: int
    max_batches: int
    panel_prompts: int
    panel_owner: tuple[str, ...]
    panel_seeds: tuple[int, ...]
    sha256: str  # the file's bytes, as a run's header holds it


def _whole(v: object, lo: int = 0) -> bool:
    return type(v) is int and v >= lo


def _mapping(raw: dict[str, Any], key: str, keys: set[str], what: str) -> dict[str, Any]:
    m = raw[key]
    if not isinstance(m, dict):
        raise FileRefused(f"{what}: {key} is a mapping")
    exact_keys(m, keys, f"{what}: {key}")
    if not all(_whole(v) for k, v in m.items() if k not in ("owner", "seeds")):
        raise FileRefused(f"{what}: {key}'s values are whole numbers from 0")
    return m


def _panel(raw: dict[str, Any], what: str) -> tuple[int, tuple[str, ...], tuple[int, ...]]:
    p = _mapping(raw, "panel", {"prompts", "owner", "seeds"}, what)
    owner, seeds = p["owner"], p["seeds"]
    if not (isinstance(owner, list) and all(isinstance(o, str) and o for o in owner) and len(set(owner)) == len(owner)):
        raise FileRefused(f"{what}: panel.owner is a list of distinct prompt ids")
    if not (isinstance(seeds, list) and seeds and all(_whole(s) and s < BASE_SEEDS for s in seeds)):
        raise FileRefused(f"{what}: panel.seeds is a list of base seeds below {BASE_SEEDS}")
    if len(set(seeds)) != len(seeds) or not len(owner) <= p["prompts"]:
        raise FileRefused(f"{what}: panel.seeds are distinct, and the owner's prompts no more than the panel's")
    return p["prompts"], tuple(owner), tuple(seeds)


def read_instrument(path: Path) -> Instrument:
    raw, what = read_yaml_mapping(path), path.name
    exact_keys(raw, {"format", "version", "seeds", "sizes", "panel"}, what)
    if raw["format"] != FORMAT:
        raise FileRefused(f"{what}: format {raw['format']!r} isn't {FORMAT!r}")
    version(raw, VERSION, what)
    seeds = _mapping(raw, "seeds", {"sample", "batch", "panel"}, what)
    sizes = _mapping(raw, "sizes", {"batch_prompts", "first_batch", "max_batches"}, what)
    if seeds["sample"] >= BASE_SEEDS or not all(sizes[k] > 0 for k in sizes):
        raise FileRefused(f"{what}: the sample seed is below {BASE_SEEDS}, and every size above 0")
    prompts, owner, panel_seeds = _panel(raw, what)
    return Instrument(
        seeds["sample"], seeds["batch"], seeds["panel"], sizes["batch_prompts"], sizes["first_batch"],
        sizes["max_batches"], prompts, owner, panel_seeds, hashlib.sha256(path.read_bytes()).hexdigest(),
    )  # fmt: skip


@functools.cache
def load_instrument() -> Instrument:
    return read_instrument(INSTRUMENT)
