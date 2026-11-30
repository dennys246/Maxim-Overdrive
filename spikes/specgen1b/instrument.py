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
_SUBCELL = {"commit", "contact_tolerance_um", "quantum", "base", "coordinate_limit_um", "readings"}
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

    @property
    def limit_cm(self) -> int:
        """§2.1's coordinate domain in whole centimetres."""
        return int(self.subcell_solids["coordinate_limit_um"]) // 10_000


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
    for key in ("contact_tolerance_um", "coordinate_limit_um"):
        value = raw["subcell_solids"][key]
        if type(value) is not int or value <= 0:
            raise FileRefused(f"{path.name}: {key} must be a positive whole number of micrometres")
    _check_rule_arms(raw["rule"], path.name)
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


def _check_rule_arms(rule: dict[str, Any], name: str) -> None:
    """Only a local B arm can be read by the rule: never C2, the hosted ceiling (O58, O97), never the A3 rerun."""
    from specgen1b.arms import B_ARMS  # noqa: PLC0415 - arms imports the reply format, which needs no instrument

    named = [*rule["rule1_arms"], *(a for pair in rule["rule2_pairs"] for a in pair)]
    if any(a not in B_ARMS for a in named):
        raise FileRefused(f"{name}: the rule reads only the local B arms {list(B_ARMS)} (O58, O97), not {named}")


@cache
def load_instrument() -> Instrument:
    return read_instrument(INSTRUMENT)
