"""Plan §6's intervals: percentile bootstrap over prompts, ``resamples`` resamples, each statistic drawing from its own
generator, seeded by the instrument's bootstrap seed and the statistic's name (the formula of stage 1's
``score.rng_for``), so an interval never depends on what else was scored. With one sample per prompt and arm (plan §2)
the prompt bootstrap is a plain bootstrap.

A value is (numerator, denominator) per prompt, so a weighted estimate (C0 with the 25% sample counted 4 times) is
bootstrapped with its weights carried (plan §6). Levels are two-sided, from the family-wise 95% Bonferroni-split over
the comparisons each rule makes per model: 98.75% for rule 1's four lower bounds, 98.33% for rule 2's three pairs.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from typing import Any

import numpy as np

from specgen1b.instrument import Instrument

FAMILY_WISE = 0.95


def level(comparisons: int) -> float:
    """The two-sided level of each of ``comparisons`` intervals that hold together at 95% (Bonferroni)."""
    return 1 - (1 - FAMILY_WISE) / comparisons


def rng_for(seed: int, name: str) -> np.random.Generator:
    """One statistic's own generator: the seed and the statistic's name, as stage 1's ``score.rng_for`` makes it."""
    words = np.frombuffer(hashlib.sha256(name.encode("utf-8")).digest()[:16], dtype="<u4").tolist()
    return np.random.default_rng([seed, *words])


def bounds(draws: np.ndarray[Any, np.dtype[np.float64]], lvl: float) -> tuple[float, float]:
    """The two-sided percentile interval at ``lvl``: (1 - lvl) / 2 in each tail."""
    tail = 100 * (1 - lvl) / 2
    lo, hi = np.percentile(draws, [tail, 100 - tail])
    return float(lo), float(hi)


def rate(values: Mapping[str, tuple[float, float]], name: str, lvl: float, inst: Instrument) -> dict[str, Any]:
    """Σ numerators / Σ denominators over prompts, with its bootstrap interval at ``lvl``."""
    keys = sorted(values)
    num = np.array([values[k][0] for k in keys], dtype=float)
    den = np.array([values[k][1] for k in keys], dtype=float)
    if not keys or den.sum() == 0:
        return {"rate": None, "lo": None, "hi": None, "prompts": len(keys), "level": lvl}
    resamples = inst.sizes["resamples"]
    idx = rng_for(inst.seeds["bootstrap"], name).integers(0, len(keys), size=(resamples, len(keys)))
    totals = den[idx].sum(axis=1)
    draws = np.divide(num[idx].sum(axis=1), totals, out=np.zeros(resamples), where=totals > 0)
    lo, hi = bounds(draws, lvl)
    return {"rate": float(num.sum() / den.sum()), "lo": lo, "hi": hi, "prompts": len(keys), "level": lvl}


def paired_delta(
    later: Mapping[str, tuple[float, float]],
    earlier: Mapping[str, tuple[float, float]],
    name: str,
    lvl: float,
    inst: Instrument,
) -> dict[str, Any]:
    """later - earlier over the prompts both hold, prompts resampled jointly for both arms (plan §6)."""
    keys = sorted(set(later) & set(earlier))
    if not keys:
        return {"delta": None, "lo": None, "hi": None, "prompts": 0, "level": lvl}
    ln, ld = (np.array([later[k][i] for k in keys], dtype=float) for i in (0, 1))
    en, ed = (np.array([earlier[k][i] for k in keys], dtype=float) for i in (0, 1))
    idx = rng_for(inst.seeds["bootstrap"], name).integers(0, len(keys), size=(inst.sizes["resamples"], len(keys)))
    draws = ln[idx].sum(1) / ld[idx].sum(1) - en[idx].sum(1) / ed[idx].sum(1)
    lo, hi = bounds(draws, lvl)
    delta = float(ln.sum() / ld.sum() - en.sum() / ed.sum())
    return {"delta": delta, "lo": lo, "hi": hi, "prompts": len(keys), "level": lvl}
