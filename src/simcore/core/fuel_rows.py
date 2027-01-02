"""One fuel object's rows (fire_solid §1.1, §1.2): the store's column layout, and the rows an object needs, built from
its recipe, its placement and its region before anything is appended, so the limits judge them first.

Positions are computed from whole micrometres (F13) and turned into metres once, so a segment's centre is the same
float on every machine. Every part starts at the scene's ambient temperature with the recipe's densities: each
skeleton component its mass fraction of the bulk density, each loading its written value or its variant's default
(§5.2: a scene entry takes the defaults; spec v1's variants arrive with PR (4)). Both parts of a segment hold the full
profile from the start (§1.2: the ignited part keeps its profile at zero area until a flash moves the area to it).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

import numpy as np
import numpy.typing as npt

from simcore.core.chemistry import Chemistry
from simcore.core.fuel_catalogue import Recipe
from simcore.core.fuel_geometry import ROD, SLAB, Placement, axis_of, coordinate_um, node_thicknesses_m, strips_um
from simcore.core.geometry import UM_PER_M, whole_micrometres
from simcore.core.readonly import frozen

MAX_OBJECT_ID = 2**32 - 1  # object_id is u32 (§1.1); the counter is refused at it, never wrapped
KINDS = (ROD, SLAB)  # `kind` u8 is the index here
LIVE, BURNT_OUT = 0, 1  # `state` u8
UNIGNITED, IGNITED = 0, 1  # a segment's parts, in this order
GEOMETRY = 12  # f64 per object: origin (3) and the kind's axes (3 each) and sizes, padded with zeros

Columns = Mapping[str, npt.NDArray[np.generic]]


def _columns(width: Mapping[str, tuple[str, int | None]]) -> Mapping[str, tuple[str, int | None]]:
    return MappingProxyType(dict(width))


# Each table's columns in order: (dtype, width), width None for a plain column; a width of 0 is a vector column
# with no entries (the nodes' density when the chemistry has no component). `components` is the nodes' density width.
OBJECTS = _columns(
    {
        "object_id": ("<u4", None),
        "recipe_id": ("<u2", None),
        "region_id": ("<u2", None),
        "kind": ("u1", None),
        "geometry": ("<f8", GEOMETRY),
        "state": ("u1", None),
        "removed_kg": ("<f8", None),
    }
)
SEGMENTS = _columns(
    {
        "object_id": ("<u4", None),
        "seg": ("<u4", None),
        "centre": ("<f8", 3),
        "orientation": ("<f8", 3),
        "area": ("<f8", None),
        "part_area": ("<f8", 2),
        "ignited": ("u1", 2),
        "node_offset": ("<i8", 2),
    }
)
NODE_KEYS = _columns({"object_id": ("<u4", None), "seg": ("<u4", None), "part": ("u1", None), "node": ("<u2", None)})


def node_spec(components: int) -> Mapping[str, tuple[str, int | None]]:
    """The nodes' columns, their density ``components`` wide (one per chemistry component, in id order)."""
    return MappingProxyType(
        {**NODE_KEYS, "t_k": ("<f8", None), "density": ("<f8", components), "thickness": ("<f8", None)}
    )


def empty_columns(spec: Mapping[str, tuple[str, int | None]]) -> Columns:
    return frozen_columns({n: np.zeros((0,) if w is None else (0, w), dtype=d) for n, (d, w) in spec.items()})


def frozen_columns(cols: Mapping[str, npt.NDArray[np.generic]]) -> Columns:
    return MappingProxyType({n: frozen(np.ascontiguousarray(a)) for n, a in cols.items()})


@dataclass(frozen=True)
class Rows:
    """One object's rows, built before anything is appended (`build_rows`), so the limits are judged on them first."""

    objects: Columns
    segments: Columns
    nodes: Columns
    area_m2: float
    widest_part: int


def component_order(chemistry: Chemistry) -> tuple[str, ...]:
    """The nodes' density columns: one per chemistry component, in component id order (ids are stable, names may not
    be sorted the same way)."""
    return tuple(name for _, name in sorted((c.id, name) for name, c in chemistry.components.items()))


def initial_density(recipe: Recipe, components: Sequence[str]) -> npt.NDArray[np.float64]:
    """Each component's starting density in kg/m³ of the object: a skeleton component its mass fraction of the bulk
    density, a loading its written value or its variant's default, in ``components``' order."""
    out = np.zeros(len(components), dtype="<f8")
    at = {name: i for i, name in enumerate(components)}
    for name, fraction in sorted(recipe.components.items()):
        out[at[name]] += fraction * recipe.bulk_density_kg_m3
    loadings = {**recipe.loadings, **{v.loading: v.default_kg_m3 for v in recipe.variant_specs.values()}}
    for name, kg in sorted(loadings.items()):
        out[at[name]] += kg
    return out


def _geometry(p: Placement) -> npt.NDArray[np.float64]:
    """The geometry column: a placement holds its lengths as whole micrometres, so two spellings of one placement store
    the same bytes, which the digest will hash."""
    row = np.zeros(GEOMETRY, dtype="<f8")
    values = [*p.origin_m, *(c for ax in p.axes for c in ax.unit), *p.size_m]
    row[: len(values)] = np.array(values, dtype="<f8")
    return row


def _segments(p: Placement, strip_m: float) -> tuple[list[tuple[float, float, float]], list[float]]:
    """Each strip's centre and area. A rod's strips run along its axis and their area is its side, 2πr times the strip;
    a slab's lie on its exposed face, spanning its width."""
    half = [2 * coordinate_um(c, "origin") for c in p.origin_m]  # in half micrometres: a strip's middle is whole
    along = p.axes[0]
    centres: list[tuple[float, float, float]] = []
    areas: list[float] = []
    start = 0
    for length_um in strips_um(p.length_m, strip_m):
        point = list(half)
        point[along.index] += along.sign * (2 * start + length_um)
        if p.kind == SLAB:
            width, face = p.axes[1], p.face_axis
            point[width.index] += width.sign * whole_micrometres(p.size_m[1], "width")
            point[face.index] += face.sign * 2 * whole_micrometres(p.depth_m, "thickness")
            areas.append(length_um / UM_PER_M * p.size_m[1])
        else:
            areas.append(2.0 * math.pi * p.depth_m * (length_um / UM_PER_M))
        centres.append((point[0] / (2 * UM_PER_M), point[1] / (2 * UM_PER_M), point[2] / (2 * UM_PER_M)))
        start += length_um
    return centres, areas


@dataclass(frozen=True)
class NewObject:
    """An object asked for (a scene's ``fuel:`` entry, later an ``imagine``), before it has an id or a region: its
    recipe, where it is, the temperature its nodes start at and its recipe's first node."""

    recipe: Recipe
    placement: Placement
    t_k: float
    first_node_m: float


@dataclass(frozen=True)
class Placed:
    """What one object is: its id, its recipe and its region's id, where it is, and how its nodes start."""

    object_id: int
    recipe: Recipe
    region_id: int
    placement: Placement
    t_k: float
    first_node_m: float


def build_rows(obj: Placed, components: Sequence[str], *, node_base: int) -> Rows:
    """The object's rows: one object row, a segment row per strip, and per segment and part its nodes, whose offsets
    count from ``node_base`` (the store's node rows before it, since rows only append)."""
    p, r = obj.placement, obj.recipe
    centres, areas = _segments(p, r.strip_length_m)
    profile = node_thicknesses_m(p.depth_m, obj.first_node_m, r.stretch, r.max_nodes_per_part)
    per_part, n_seg = len(profile), len(centres)
    seg = np.arange(n_seg, dtype="<u4")
    offsets = node_base + per_part * (2 * seg[:, None] + np.arange(2)[None, :])
    segments = {
        "object_id": np.full(n_seg, obj.object_id, dtype="<u4"),
        "seg": seg,
        "centre": np.array(centres, dtype="<f8").reshape(n_seg, 3),
        "orientation": np.tile(np.array(p.face_axis.unit, dtype="<f8"), (n_seg, 1)),
        "area": np.array(areas, dtype="<f8"),
        "part_area": np.stack([np.array(areas, dtype="<f8"), np.zeros(n_seg)], axis=1),
        "ignited": np.zeros((n_seg, 2), dtype="u1"),
        "node_offset": offsets.astype("<i8"),
    }
    n = n_seg * 2 * per_part
    nodes = {
        "object_id": np.full(n, obj.object_id, dtype="<u4"),
        "seg": np.repeat(seg, 2 * per_part),
        "part": np.tile(np.repeat(np.array([UNIGNITED, IGNITED], dtype="u1"), per_part), n_seg),
        "node": np.tile(np.arange(per_part, dtype="<u2"), 2 * n_seg),
        "t_k": np.full(n, obj.t_k, dtype="<f8"),
        "density": np.tile(initial_density(r, components), (n, 1)),
        "thickness": np.tile(np.array(profile, dtype="<f8"), 2 * n_seg),
    }
    objects = {
        "object_id": np.array([obj.object_id], dtype="<u4"),
        "recipe_id": np.array([r.id], dtype="<u2"),
        "region_id": np.array([obj.region_id], dtype="<u2"),
        "kind": np.array([KINDS.index(p.kind)], dtype="u1"),
        "geometry": _geometry(p)[None, :],
        "state": np.array([LIVE], dtype="u1"),
        "removed_kg": np.zeros(1, dtype="<f8"),
    }
    return Rows(frozen_columns(objects), frozen_columns(segments), frozen_columns(nodes), math.fsum(areas), per_part)


def placement_of(kind: int, geometry: npt.NDArray[np.float64]) -> Placement:
    """An object row's placement, read back from its ``kind`` and ``geometry`` columns (``_geometry``'s layout)."""
    name = KINDS[kind]
    axes, sizes = (1, 2) if name == ROD else (2, 3)
    g = [float(v) for v in geometry]
    found = tuple(axis_of(g[3 + 3 * i : 6 + 3 * i], "a stored axis") for i in range(axes))
    origin = (g[0], g[1], g[2])
    return Placement(name, origin, found, tuple(g[3 + 3 * axes : 3 + 3 * axes + sizes]))
