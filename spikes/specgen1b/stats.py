"""Plan §6's intervals: percentile bootstrap over prompts, ``resamples`` resamples, each statistic drawing from its own
generator, seeded by the instrument's bootstrap seed and the statistic's name (the formula of stage 1's
``score.rng_for``), so an interval never depends on what else was scored. With one sample per prompt and arm (plan §2)
the prompt bootstrap is a plain bootstrap.

A value is (numerator, denominator) per prompt, so a weighted estimate (C0 with the 25% sample counted 4 times) is
bootstrapped with its weights carried (plan §6). Levels are two-sided, from the family-wise 95% Bonferroni-split over
the comparisons each rule makes per model: 98.75% for rule 1's four arms (each arm's two bounds an intersection,
O106), 98.33% for rule 2's three pairs. Rule 1's precision is the one exception to the bootstrap: a binomial count
over the candidates, a few dozen per arm, where the percentile bootstrap undercovers, so it takes the exact
Clopper-Pearson bound (owner, 2026-11-30; O106).
"""

from __future__ import annotations

import hashlib
import math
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


def _tail_at_least(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p), each term summed in log space, so no count overflows a float."""
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    log_p, log_q = math.log(p), math.log1p(-p)
    return math.fsum(
        math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * log_p + (n - i) * log_q)
        for i in range(k, n + 1)
    )


def exact_lower(k: int, n: int, lvl: float) -> float | None:
    """The Clopper-Pearson lower bound of a binomial proportion, k of n, at two-sided ``lvl``: the p at which
    P(X >= k) equals the lower tail (1 - lvl) / 2, found by bisection to 1e-12 (the tail rises with p). None for n = 0;
    0 for k = 0."""
    if n == 0:
        return None
    if k == 0:
        return 0.0
    tail, lo, hi = (1 - lvl) / 2, 0.0, 1.0
    while hi - lo > 1e-12:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if _tail_at_least(k, n, mid) > tail else (mid, hi)
    return lo


def precision(values: Mapping[str, tuple[float, float]], lvl: float) -> dict[str, Any]:
    """Rule 1's precision (O106): yes among the candidates, summed over prompts, with its exact lower bound."""
    k = int(sum(v[0] for v in values.values()))
    n = int(sum(v[1] for v in values.values()))
    return {"rate": k / n if n else None, "lo": exact_lower(k, n, lvl), "yes": k, "candidates": n, "level": lvl}


def calls_per(values: Mapping[str, tuple[float, float]], name: str, lvl: float, inst: Instrument) -> dict[str, Any]:
    """Rule 1's cost (O106): model calls per delivered object, Σ calls / Σ C1 candidates over prompts, with its upper
    bound from the prompt bootstrap. A resample that delivers nothing costs without bound, never 0."""
    keys = sorted(values)
    calls = np.array([values[k][0] for k in keys], dtype=float)
    cands = np.array([values[k][1] for k in keys], dtype=float)
    if not keys or cands.sum() == 0:
        return {"rate": None, "hi": None, "unbounded": True, "prompts": len(keys), "level": lvl}
    resamples = inst.sizes["resamples"]
    idx = rng_for(inst.seeds["bootstrap"], name).integers(0, len(keys), size=(resamples, len(keys)))
    delivered = cands[idx].sum(axis=1)
    draws = np.divide(calls[idx].sum(axis=1), delivered, out=np.full(resamples, np.inf), where=delivered > 0)
    # The order statistic at or above the upper percentile: no interpolation across an unbounded draw, and never below
    # the interpolated bound, so the upper bound stays conservative.
    hi = float(np.percentile(draws, 100 - 100 * (1 - lvl) / 2, method="higher"))
    # An unbounded upper bound is reported as None with the flag, never as JSON's non-standard Infinity.
    bounded = math.isfinite(hi)
    return {"rate": float(calls.sum() / cands.sum()), "hi": hi if bounded else None, "unbounded": not bounded,
            "prompts": len(keys), "level": lvl}  # fmt: skip
