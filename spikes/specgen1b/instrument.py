"""``instrument.yaml``, read once and held as a frozen value (brief §7: the instrument is fixed at pre-registration)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from specgen1b import HERE
from specgen1b.arms import B_ARMS
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

INSTRUMENT = HERE / "instrument.yaml"
_KEYS = {
    "version", "subcell_solids", "stage1_a3_runs", "reach_cm", "retries", "functions", "failures", "seeds", "sizes",
    "rule", "final_test",
}  # fmt: skip
_SUBCELL = {"commit", "contact_tolerance_um", "quantum", "base", "coordinate_limit_um", "readings"}
_SEEDS = {"slice", "iteration_labels", "test_labels", "blinding", "bootstrap", "sample"}
_SIZES = {"slice_prompts", "labels_per_cell", "test_fault_sample", "max_packs", "resamples"}
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_RULE = {"P_q", "C_max", "rule1_arms", "rule2_pairs", "rule2_metric"}
_FINAL = {"pack_sha256", "c2_model", "c2_spend_cap_usd"}
_MODEL_ID = re.compile(r"^[a-z0-9][a-z0-9.-]{0,63}$")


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
    stage1_a3_runs: dict[str, str]
    final_test: dict[str, Any]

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
    sections = (
        ("subcell_solids", _SUBCELL),
        ("seeds", _SEEDS),
        ("sizes", _SIZES),
        ("rule", _RULE),
        ("final_test", _FINAL),
    )
    for key, keys in sections:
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
    runs = raw["stage1_a3_runs"]
    pinned = isinstance(runs, dict) and set(runs) == {"R", "S"}
    if not (pinned and all(type(h) is str and _HEX64.fullmatch(h) for h in runs.values())):
        raise FileRefused(f"{path.name}: stage1_a3_runs pins R's and S's run files, each by a SHA-256")
    p_q, c_max = raw["rule"]["P_q"], raw["rule"]["C_max"]  # rule 1's bars (brief §8, O106)
    if type(p_q) is not float or not 0 < p_q < 1:
        raise FileRefused(f"{path.name}: rule P_q must be a proportion between 0 and 1, not {p_q!r}")
    if type(c_max) not in (int, float) or not 1 <= c_max < float("inf"):
        raise FileRefused(f"{path.name}: rule C_max must be a number of model calls of at least 1, not {c_max!r}")
    _check_final_test(raw["final_test"], path.name)
    return Instrument(
        subcell_solids=dict(raw["subcell_solids"]),
        reach_cm=int(raw["reach_cm"]),
        retries=int(raw["retries"]),
        functions=tuple(raw["functions"]),
        failures=tuple(raw["failures"]),
        seeds=dict(raw["seeds"]),
        sizes=dict(raw["sizes"]),
        rule=dict(raw["rule"]),
        stage1_a3_runs=dict(raw["stage1_a3_runs"]),
        final_test=dict(raw["final_test"]),
    )


def _check_final_test(final: dict[str, Any], name: str) -> None:
    """The frozen pack by its SHA-256 (O107), C2's model as an API id, lower case (O109), so never R or S, and its
    cap a positive whole number of dollars (O109)."""
    pack, model, cap = final["pack_sha256"], final["c2_model"], final["c2_spend_cap_usd"]
    if not (type(cap) is int and cap > 0):
        raise FileRefused(f"{name}: final_test c2_spend_cap_usd is a positive whole number of dollars, not {cap!r}")
    if not (type(pack) is str and _HEX64.fullmatch(pack)):
        raise FileRefused(f"{name}: final_test pack_sha256 is the frozen pack's SHA-256, not {pack!r}")
    if not (type(model) is str and _MODEL_ID.fullmatch(model)):
        raise FileRefused(f"{name}: final_test c2_model is a hosted model's id, not {model!r}")


def _check_rule_arms(rule: dict[str, Any], name: str) -> None:
    """Only a local B arm can be read by the rule: never C2, the hosted ceiling (O58, O97), never the A3 rerun."""

    named = [*rule["rule1_arms"], *(a for pair in rule["rule2_pairs"] for a in pair)]
    if any(a not in B_ARMS for a in named):
        raise FileRefused(f"{name}: the rule reads only the local B arms {list(B_ARMS)} (O58, O97), not {named}")


@cache
def load_instrument() -> Instrument:
    return read_instrument(INSTRUMENT)
