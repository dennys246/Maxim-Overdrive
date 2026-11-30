"""``instrument.yaml``, read once and held as a frozen value (brief §7: the instrument is fixed at pre-registration)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from specgen1b import HERE
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

INSTRUMENT = HERE / "instrument.yaml"
_KEYS = {"version", "subcell_solids", "reach_cm", "retries", "functions", "failures", "seeds", "sizes", "rule"}
_SUBCELL = {"commit", "contact_tolerance_um", "quantum", "base"}
_SEEDS = {"slice", "iteration_labels", "test_labels", "blinding", "bootstrap", "sample"}
_SIZES = {"slice_prompts", "labels_per_cell", "test_fault_sample", "max_packs", "resamples"}
_RULE = {"P", "rule1_arms", "rule2_pairs", "rule2_metric"}


@dataclass(frozen=True)
class Instrument:
    subcell_solids: dict[str, Any]
    reach_cm: int
    retries: int
    functions: tuple[str, ...]
    failures: tuple[str, ...]
    seeds: dict[str, int]
    sizes: dict[str, Any]
    rule: dict[str, Any]

    @property
    def contact_tolerance_um(self) -> int:
        tol: int = self.subcell_solids["contact_tolerance_um"]
        return tol


def read_instrument(path: Path) -> Instrument:
    raw = read_yaml_mapping(path)
    exact_keys(raw, _KEYS, path.name)
    version(raw, 1, path.name)
    for key, keys in (("subcell_solids", _SUBCELL), ("seeds", _SEEDS), ("sizes", _SIZES), ("rule", _RULE)):
        exact_keys(raw[key], keys, f"{path.name}: {key}")
    for name in ("functions", "failures"):
        values = raw[name]
        if not (isinstance(values, list) and values and all(isinstance(v, str) for v in values)):
            raise FileRefused(f"{path.name}: {name} must be a non-empty list of strings")
        if len(set(values)) != len(values):
            raise FileRefused(f"{path.name}: {name} repeats a value")
    tol = raw["subcell_solids"]["contact_tolerance_um"]
    if type(tol) is not int or tol <= 0:
        raise FileRefused(f"{path.name}: contact_tolerance_um must be a positive whole number of micrometres")
    return Instrument(
        subcell_solids=dict(raw["subcell_solids"]),
        reach_cm=int(raw["reach_cm"]),
        retries=int(raw["retries"]),
        functions=tuple(raw["functions"]),
        failures=tuple(raw["failures"]),
        seeds=dict(raw["seeds"]),
        sizes=dict(raw["sizes"]),
        rule=dict(raw["rule"]),
    )


@cache
def load_instrument() -> Instrument:
    return read_instrument(INSTRUMENT)
