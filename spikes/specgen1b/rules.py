"""Step 5 (brief §4): the upcoming spec rules on authored geometry, ``parts_overlap`` (subcell_solids.md §4.2) and
``parts_disconnected`` (§8.4), reporting every fault; and the diagnostics, which are never fed back.

A primitive is a part of the converted spec (§11.2), so every fault names primitive indices; in r1 each also names its
primitive's plan index, for H2's feedback (brief §3, §4).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from simcore.core.scene import Box, Cylinder, Primitive
from specgen1b import solids
from specgen1b.faults import RULES, Fault


def _with_parts(at: dict[str, int], owners: Sequence[int] | None) -> tuple[tuple[str, int], ...]:
    """The fault's indices, each primitive joined by its plan index when the reply had a plan."""
    out = dict(at)
    if owners is not None:
        out["part"] = owners[at["primitive"]]
        if "other_primitive" in at:
            out["other_part"] = owners[at["other_primitive"]]
    return tuple(out.items())


def faults(judged: solids.Structure, owners: Sequence[int] | None) -> tuple[Fault, ...]:
    """Every overlapping pair in index order, then every disconnected primitive in index order."""
    found = [
        Fault(RULES, "parts_overlap", None, _with_parts({"primitive": i, "other_primitive": j}, owners))
        for i, j in judged.overlapping
    ]
    found += [
        Fault(RULES, "parts_disconnected", None, _with_parts({"primitive": i}, owners)) for i in judged.disconnected
    ]
    return tuple(found)


@dataclass(frozen=True)
class Diagnostics:
    """S3 (brief §4, §5): never fed back, deciding nothing."""

    components: int  # connected components ignoring the floor (E3)
    com_over_base: bool  # the centre of mass lies over the base's footprint, a preview of stability (§8.3)


def diagnose(prims: Sequence[Primitive], judged: solids.Structure, densities: Mapping[str, float]) -> Diagnostics:
    return Diagnostics(judged.components, _com_over_base(prims, judged.base, densities))


def _com_over_base(prims: Sequence[Primitive], base: frozenset[int], densities: Mapping[str, float]) -> bool:
    """Whether the centre of mass, by stage 1's densities (the material table), projects into the convex hull of the
    base parts' footprints. Floats, and a disc as a 64-gon: a diagnostic's precision, never a verdict's."""
    masses = [p.volume_m3 * densities[p.material] for p in prims]
    total = sum(masses)
    com = (
        sum(m * p.centroid_m[0] for m, p in zip(masses, prims, strict=True)) / total,
        sum(m * p.centroid_m[1] for m, p in zip(masses, prims, strict=True)) / total,
    )
    points = [pt for i in sorted(base) for pt in _outline(prims[i])]
    return _in_hull(com, _hull(points))


def _outline(p: Primitive) -> list[tuple[float, float]]:
    if isinstance(p, Box):
        (x0, y0, _), (x1, y1, _) = p.min_m, p.max_m
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    assert isinstance(p, Cylinder)
    (cx, cy), r = p.center_xy_m, p.radius_m
    return [(cx + r * math.cos(2 * math.pi * k / 64), cy + r * math.sin(2 * math.pi * k / 64)) for k in range(64)]


def _cross(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Andrew's monotone chain, counter-clockwise."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower: list[tuple[float, float]] = []
    upper: list[tuple[float, float]] = []
    for chain, seq in ((lower, pts), (upper, reversed(pts))):
        for p in seq:
            while len(chain) >= 2 and _cross(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
    return lower[:-1] + upper[:-1]


def _in_hull(q: tuple[float, float], hull: list[tuple[float, float]]) -> bool:
    if len(hull) < 3:
        return False  # a base with no area (never, with whole-centimetre parts) holds nothing up
    return all(_cross(hull[k], hull[(k + 1) % len(hull)], q) >= 0 for k in range(len(hull)))
