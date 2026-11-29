"""The probe's synthetic people: features, distributions, ranges, twins, encounters and frames (protocol §4).

Pure numpy; no Maxim import, so the same population feeds every layer. Every random draw comes from the generator
the caller passes, which the caller seeds from (cell index, seed) (protocol §5).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# The protocol's feature order (§4). Hue is one feature carried by two sensors (cos, sin), since hue is circular.
FEATURES: tuple[str, ...] = (
    "height",
    "shoulder",
    "pitch",
    "hue",
    "clothing_lightness",
    "gait",
    "hair_lightness",
    "bmi",
    "stride",
    "head",
)
CLOTHING = frozenset({"hue", "clothing_lightness"})

# Loose ranges: physical limits (protocol §4). Hue components run from -1 to 1.
LOOSE: dict[str, tuple[float, float]] = {
    "height": (1.2, 2.2),
    "shoulder": (0.28, 0.50),
    "pitch": (60.0, 400.0),
    "hue_cos": (-1.0, 1.0),
    "hue_sin": (-1.0, 1.0),
    "clothing_lightness": (0.0, 1.0),
    "gait": (0.4, 2.2),
    "hair_lightness": (0.0, 1.0),
    "bmi": (14.0, 50.0),
    "stride": (0.4, 1.1),
    "head": (0.12, 0.18),
}


def sensors_of(features: tuple[str, ...]) -> tuple[str, ...]:
    """The sensor names a feature set produces, hue as two."""
    out: list[str] = []
    for f in features:
        out.extend(("hue_cos", "hue_sin") if f == "hue" else (f,))
    return tuple(out)


def _draw_bodies(rng: np.random.Generator, n: int) -> dict[str, np.ndarray]:
    """Draw n people's features from the §4 table (sex 50/50; height-shoulder r 0.5, height-stride r 0.7)."""
    male = rng.random(n) < 0.5
    z_h = rng.standard_normal(n)
    z_s = 0.5 * z_h + np.sqrt(1 - 0.5**2) * rng.standard_normal(n)
    z_st = 0.7 * z_h + np.sqrt(1 - 0.7**2) * rng.standard_normal(n)
    hue = rng.uniform(0.0, 2 * np.pi, n)
    return {
        "height": np.where(male, 1.75 + 0.07 * z_h, 1.62 + 0.065 * z_h),
        "shoulder": np.where(male, 0.40, 0.36) + 0.02 * z_s,
        "pitch": np.where(male, 120.0 + 20.0 * rng.standard_normal(n), 195.0 + 25.0 * rng.standard_normal(n)),
        "hue_cos": np.cos(hue),
        "hue_sin": np.sin(hue),
        "clothing_lightness": rng.uniform(0.0, 1.0, n),
        "gait": 1.3 + 0.15 * rng.standard_normal(n),
        "hair_lightness": rng.uniform(0.0, 1.0, n),
        "bmi": 25.0 + 4.0 * rng.standard_normal(n),
        "stride": 0.75 + 0.07 * z_st,
        "head": 0.15 + 0.006 * rng.standard_normal(n),
    }


@dataclass(frozen=True)
class Reference:
    """The generating distribution's tight ranges and per-sensor SDs, from 10^6 draws on a fixed seed (§4)."""

    tight: dict[str, tuple[float, float]]
    sd: dict[str, float]
    r: dict[str, float]


def reference() -> Reference:
    draws = _draw_bodies(np.random.default_rng(20261125), 1_000_000)
    tight = {k: (float(np.percentile(v, 1)), float(np.percentile(v, 99))) for k, v in draws.items()}
    for k in ("hue_cos", "hue_sin"):
        tight[k] = (-1.0, 1.0)
    r = {f"height~{k}": float(np.corrcoef(draws["height"], draws[k])[0, 1]) for k in ("shoulder", "stride")}
    return Reference(tight=tight, sd={k: float(np.std(v)) for k, v in draws.items()}, r=r)


@dataclass(frozen=True)
class Population:
    """P people: base values per sensor (P,), which twin pairs exist, and each person's partner (-1 if none)."""

    base: dict[str, np.ndarray]
    twin_of: np.ndarray


def _renormalize_hue(values: dict[str, np.ndarray]) -> None:
    norm = np.hypot(values["hue_cos"], values["hue_sin"])
    norm = np.where(norm == 0.0, 1.0, norm)
    values["hue_cos"] = values["hue_cos"] / norm
    values["hue_sin"] = values["hue_sin"] / norm


def draw_population(rng: np.random.Generator, p: int, twins: bool, ref: Reference) -> Population:
    """P people; with twins, floor(0.2 P / 2) pairs replace the last people (partner plus clipped noise, §4)."""
    base = _draw_bodies(rng, p)
    twin_of = np.full(p, -1)
    pairs = int(0.2 * p) // 2 if twins else 0
    for k in range(pairs):
        partner, twin = k, p - 1 - k
        for name, values in base.items():
            jitter = np.clip(rng.normal(0.0, 0.25 * ref.sd[name]), -0.5 * ref.sd[name], 0.5 * ref.sd[name])
            values[twin] = values[partner] + jitter
        twin_of[partner], twin_of[twin] = twin, partner
    _renormalize_hue(base)
    return Population(base=base, twin_of=twin_of)


def frames(
    rng: np.random.Generator,
    pop: Population,
    sensors: tuple[str, ...],
    *,
    sigma_w: float,
    stress: bool,
    ref: Reference,
    k: int = 5,
    per_encounter: int = 3,
) -> np.ndarray:
    """Frames as an array (P, K, frames, sensors) in physical units (§4).

    Encounter 0 is the person as drawn; with stress, each return encounter redraws clothing (hue and clothing
    lightness). Every frame adds Gaussian noise of sigma_w times the sensor's between-person SD; hue components are
    then put back on the unit circle.
    """
    p = len(pop.twin_of)
    out = np.empty((p, k, per_encounter, len(sensors)))
    for enc in range(k):
        values = {s: pop.base[s].copy() for s in sensors}
        if stress and enc > 0:
            hue = rng.uniform(0.0, 2 * np.pi, p)
            for s, v in (("hue_cos", np.cos(hue)), ("hue_sin", np.sin(hue)), ("clothing_lightness", rng.random(p))):
                if s in values:
                    values[s] = v
        for fr in range(per_encounter):
            noisy = {s: values[s] + rng.normal(0.0, sigma_w * ref.sd[s], p) for s in sensors}
            if "hue_cos" in noisy:
                _renormalize_hue(noisy)
            out[:, enc, fr, :] = np.stack([noisy[s] for s in sensors], axis=1)
    return out
