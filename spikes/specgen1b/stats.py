"""Plan §6's intervals: percentile bootstrap over prompts, 10,000 resamples, each statistic drawing from its own
generator (seed 0 and the statistic's name, as stage 1's ``score.rng_for``), so an interval never depends on what
else was scored. With one sample per prompt and arm (plan §2) the prompt bootstrap is a plain bootstrap.

A value is (numerator, denominator) per prompt, so a weighted estimate (C0 with the 25% sample counted 4 times) is
bootstrapped with its weights carried (plan §6). Levels are two-sided, from the family-wise 95% Bonferroni-split over
the comparisons each rule makes per model: 98.75% for rule 1's four lower bounds, 98.33% for rule 2's three pairs.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import score  # stage 1's, read-only: rng_for

FAMILY_WISE = 0.95


def level(comparisons: int) -> float:
    """The two-sided level of each of ``comparisons`` intervals that hold together at 95% (Bonferroni)."""
    return 1 - (1 - FAMILY_WISE) / comparisons


def _bounds(draws: np.ndarray[Any, np.dtype[np.float64]], lvl: float) -> tuple[float, float]:
    tail = 100 * (1 - lvl) / 2
    lo, hi = np.percentile(draws, [tail, 100 - tail])
    return float(lo), float(hi)


def rate(values: Mapping[str, tuple[float, float]], name: str, lvl: float, resamples: int) -> dict[str, Any]:
    """Σ numerators / Σ denominators over prompts, with its bootstrap interval at ``lvl``."""
    keys = sorted(values)
    num = np.array([values[k][0] for k in keys], dtype=float)
    den = np.array([values[k][1] for k in keys], dtype=float)
    if not keys or den.sum() == 0:
        return {"rate": None, "lo": None, "hi": None, "prompts": len(keys), "level": lvl}
    idx = score.rng_for(name).integers(0, len(keys), size=(resamples, len(keys)))
    totals = den[idx].sum(axis=1)
    draws = np.divide(num[idx].sum(axis=1), totals, out=np.zeros(resamples), where=totals > 0)
    lo, hi = _bounds(draws, lvl)
    return {"rate": float(num.sum() / den.sum()), "lo": lo, "hi": hi, "prompts": len(keys), "level": lvl}


def paired_delta(
    later: Mapping[str, tuple[float, float]],
    earlier: Mapping[str, tuple[float, float]],
    name: str,
    lvl: float,
    resamples: int,
) -> dict[str, Any]:
    """later - earlier over the prompts both hold, prompts resampled jointly for both arms (plan §6)."""
    keys = sorted(set(later) & set(earlier))
    if not keys:
        return {"delta": None, "lo": None, "hi": None, "prompts": 0, "level": lvl}
    ln, ld = (np.array([later[k][i] for k in keys], dtype=float) for i in (0, 1))
    en, ed = (np.array([earlier[k][i] for k in keys], dtype=float) for i in (0, 1))
    idx = score.rng_for(name).integers(0, len(keys), size=(resamples, len(keys)))
    draws = ln[idx].sum(1) / ld[idx].sum(1) - en[idx].sum(1) / ed[idx].sum(1)
    lo, hi = _bounds(draws, lvl)
    delta = float(ln.sum() / ld.sum() - en.sum() / ed.sum())
    return {"delta": delta, "lo": lo, "hi": hi, "prompts": len(keys), "level": lvl}
