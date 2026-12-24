"""Imagined objects enter the world as specs, never as free-form assets.

A generator on the world's side (docs/design/boundaries.md section 5.3) proposes an object as primitives made of known
materials, in metres, relative to the object's origin. Before anything exists, the spec must pass the world's rules:
every material is in the table, the object fits its size limit and its mass budget, and the space it would occupy is
free. A passed spec is voxelized into the grid like any authored primitive, so an imagined crate burns and breaks
like a real one.

Rendering assets (meshes, textures, sounds) are derived from the same spec and the material table, not generated
separately; see docs/architecture.md.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from typing import ClassVar

import numpy as np

from simcore.core import grid as cells
from simcore.core import topology
from simcore.core.checks import IDENTITY_KEY_CHARS, entity_key, finite_vector, identity_key, known_keys, shown
from simcore.core.geometry import Mask
from simcore.core.grid import REGION_NAME, Footprint, MaterialGrid
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Box, Cylinder, Primitive, boxes_overlap, footprint_of, primitives_from_data
from simcore.core.schema import Field, Real, Schema, Whole

# Budget(max_mass_kg=nan) once built, and removed the mass limit; so each limit is held to its rule (boundaries §5.1).
# It is also the action limits' ``imagine:`` section (``simcore.core.limits``), the budget's one data home (O178 Q5).
BUDGET = Schema(
    (
        Field("max_mass_kg", Real(lo=0.0, lo_open=True), units="kg"),
        Field("max_extent_m", Real(lo=0.0, lo_open=True), units="m"),
        Field("max_primitives", Whole(1, 4096), units="primitives"),  # at most a scene's (scene.MAX_PRIMITIVES)
        # the name is its record's target, an identity key
        Field("max_name_chars", Whole(1, IDENTITY_KEY_CHARS), units="characters"),
    )
)


@dataclass(frozen=True)
class Budget:
    """What one imagined object may cost. Every limit is checked before a cell is allocated (boundaries §5.4)."""

    max_mass_kg: float = 500.0
    max_extent_m: float = 3.0
    max_primitives: int = 32  # each primitive costs a full-grid mask to voxelize, one at a time
    max_name_chars: int = 64

    def __post_init__(self) -> None:
        # Validating constructor (boundaries §5.1): Budget(max_mass_kg=nan) once built, and removed the mass limit.
        for name, value in BUDGET.check(asdict(self), "budget").items():
            object.__setattr__(self, name, value)


# A record's world-edit requests, as stage 2 hands them to its batch (sim_core.md §5.1): named here so the applier,
# which never applies an edit itself, needn't import Topology to pass them on.
Requests = Iterable[topology.Request]

# TEMPORARY(phase1): DEFAULT_BUDGET and Budget's field defaults copy data/world/actions.yaml's imagine: values, a
# tunable stated twice: stage 1c's parts.py and its tests read DEFAULT_BUDGET, and stage 1b's loop test builds Budget()
# from the defaults, all without a world; tests/test_imagination.py holds the copy equal to the data. The real fix:
# those readers take the data's budget (stage 1c's next build step, and stage 1b's test with it), then this constant
# and the field defaults go. No code under src/ reads it: a simulation's budget is its world's
# (`ActionLimits.imagine`; boundaries §12 item 4).
DEFAULT_BUDGET = Budget()


class SpecRejected(Refused):
    """The world refused an imagined object. Its code is what an agent is told; the message says why, in words, for
    logs, tests and the player's own view."""


def _offset(p: Primitive, o: tuple[float, float, float]) -> Primitive:
    if isinstance(p, Box):
        (x0, y0, z0), (x1, y1, z1) = p.min_m, p.max_m
        return Box((x0 + o[0], y0 + o[1], z0 + o[2]), (x1 + o[0], y1 + o[1], z1 + o[2]), p.material)
    return Cylinder(
        (p.center_xy_m[0] + o[0], p.center_xy_m[1] + o[1]), p.radius_m, (p.z_m[0] + o[2], p.z_m[1] + o[2]), p.material
    )


# The keys an imagined object may carry; each is checked by `parse` itself, with its own refusal ("needs a name", "at
# least one primitive"). A new one (a description, provenance, a licence) is added here and to the content its id
# hashes, as one list (docs/design/ip_and_licensing.md, section 6).
SPEC_KEYS = frozenset({"name", "primitives"})


def _within_budget(spec: Mapping[object, object], budget: Budget) -> None:
    """The counts and lengths a spec may carry, checked before any primitive is built or any cell is allocated."""
    name, listed = spec.get("name"), spec.get("primitives", [])
    if isinstance(name, str) and len(name) > budget.max_name_chars:
        message = f"an imagined object's name is at most {budget.max_name_chars} characters"
        raise SpecRejected(message, code=RefusalCode.OVER_BUDGET, field="name")
    if isinstance(listed, Sequence) and len(listed) > budget.max_primitives:
        message = f"too many primitives: {len(listed)}, the limit is {budget.max_primitives}"
        raise SpecRejected(message, code=RefusalCode.OVER_BUDGET, field="primitives")


def _named(name: object) -> str:
    """A region's one name rule (grid.REGION_NAME), and an identity key's, since the name is its imagine record's
    target (delta DW1: the region rule lets a zero-width joiner through, the key's refuses it). An LLM's name is the
    most hostile one there is."""
    try:
        return identity_key(REGION_NAME.convert(name, "an imagined object's name"), "an imagined object's name")
    except Refused as exc:
        raise SpecRejected(str(exc), code=exc.code) from exc


@contextmanager
def _malformed() -> Iterator[None]:
    """Report a Refused as a malformed spec, keeping the code and field it was found with (schema, checks or a
    primitive's constructor)."""
    try:
        yield
    except Refused as exc:
        raise SpecRejected(f"malformed spec: {exc}", code=exc.code, field=exc.field) from exc


def _placed(
    origin_m: object, authored: tuple[Primitive, ...]
) -> tuple[tuple[float, float, float], tuple[Primitive, ...]]:
    """The origin as three finite numbers and the primitives offset to it, or SpecRejected: offsetting re-validates,
    so a primitive that is valid where it was authored but not where it lands is refused too."""
    with _malformed():
        x, y, z = finite_vector(origin_m, 3, "origin_m")
        placed = tuple(_offset(p, (x, y, z)) for p in authored)
    if not placed:
        raise SpecRejected("an imagined object needs at least one primitive", code=RefusalCode.MISSING_FIELD)
    return (x, y, z), placed


@dataclass(frozen=True)
class Imagine:
    """An imagined object as a typed action (boundaries §6.2: ``imagine`` logs its typed spec): its name, where its
    origin is in the world, and its primitives as authored, relative to that origin. Built by `parse` (stage 1) or by
    hand; either way the name obeys the region name rule, the origin is finite and every primitive is valid where it
    lands, or the action is refused. What the world can't judge without the world (materials, ownership, occupancy)
    and the extent and mass budgets are stage 2's (`judge`), in the order `place` always judged them."""

    edits_cells: ClassVar[bool] = True  # an accepted object is painted in its record's tick
    name: str
    origin_m: tuple[float, float, float]
    primitives: tuple[Primitive, ...]

    def __post_init__(self) -> None:
        # Exactly a Box or a Cylinder: a subclass could skip their checks, and it would be logged as the typed spec.
        if not isinstance(self.primitives, tuple) or not all(type(p) in {Box, Cylinder} for p in self.primitives):
            raise SpecRejected(
                "an imagined object's primitives must be a tuple of primitives", code=RefusalCode.BAD_SHAPE
            )
        object.__setattr__(self, "name", _named(self.name))
        origin, _ = _placed(self.origin_m, self.primitives)
        object.__setattr__(self, "origin_m", origin)

    @property
    def placed(self) -> tuple[Primitive, ...]:
        """The primitives where they land in the world."""
        return _placed(self.origin_m, self.primitives)[1]

    def check(self, limits: object, *, tick_us: int) -> None:
        """Every action has one, for the `Action` union; the applier sends an imagined object to `judge` before any
        action's `check` would run, and `judge` holds it to the world's `ActionLimits.imagine`, its `Budget`."""


def parse(spec: object, origin_m: object, budget: Budget) -> Imagine:
    """Stage 1 of ``imagine`` (boundaries §5.3, §6.1): an untrusted spec and origin as a typed `Imagine`, or
    SpecRejected saying why. It reads nothing from the world, so it runs wherever the spec arrives. Of ``budget`` it
    holds only what needs no world, the primitive count and the name's length, before a primitive is built; extent and
    mass are stage 2's, against the world's budget (`ActionLimits.imagine`), whatever ``budget`` says (round 1 A1).
    ``spec`` usually comes from an LLM, so every malformed shape is a rejection, never another exception."""
    if not isinstance(spec, Mapping):
        message = f"an imagined object must be a mapping, got {type(spec).__name__}"
        raise SpecRejected(message, code=RefusalCode.BAD_SHAPE)
    try:
        known_keys(spec, "an imagined object", required=(), optional=SPEC_KEYS)
    except Refused as exc:  # reported as the refusal, with its code
        raise SpecRejected(str(exc), code=exc.code, field=exc.field) from exc
    _within_budget(spec, budget)
    name = _named(spec.get("name"))
    with _malformed():  # the origin first, then the primitives, as place always read them
        finite_vector(origin_m, 3, "origin_m")
        authored = primitives_from_data(spec.get("primitives", []))
    origin, _ = _placed(origin_m, authored)
    return Imagine(name, origin, authored)


@dataclass(frozen=True)
class Judged:
    """An imagined object the world accepted: what `requests` paints and names, its mass in kg, and the cells it
    makes solid (its primitives' masks unioned once, by the occupancy check: PR 3a's review, Performance SF-2)."""

    name: str
    placed: tuple[Primitive, ...]
    footprint: Footprint
    mass_kg: float
    cells: Mask = field(compare=False, repr=False)  # read-only


def _materials(grid: MaterialGrid, placed: tuple[Primitive, ...]) -> None:
    for p in placed:
        if p.material not in grid.materials:
            message = f"{shown(p.material)} is not a material this world knows"
            raise SpecRejected(message, code=RefusalCode.UNKNOWN_MATERIAL)
        if p.material == "air":
            raise SpecRejected("objects cannot be made of air", code=RefusalCode.NOT_SOLID)


def _within_world_rules(grid: MaterialGrid, placed: tuple[Primitive, ...], budget: Budget) -> tuple[Footprint, float]:
    """The footprint and mass of the placed primitives, or SpecRejected, judged from authored geometry alone: no cell
    is allocated, and the answer is the same at every grid spacing (boundaries §5.4: budgets before allocation)."""
    footprint = footprint_of(placed)
    (x0, y0, z0), (x1, y1, z1) = footprint.bounds_m
    across_m = max(x1 - x0, y1 - y0, z1 - z0)
    if across_m > budget.max_extent_m + 1e-9:
        message = f"too large: {across_m:.2f} m across, the limit is {budget.max_extent_m:g} m"
        raise SpecRejected(message, code=RefusalCode.OVER_BUDGET)
    # The same boundary as authored scenes (scene._check_no_solid_overlaps): an imagined object may not sit inside a
    # named solid's footprint, even in air carved into it, or a strike on that solid could break the new object.
    for other, region in grid.regions.items():
        if region.solid and any(boxes_overlap(region.footprint.bounds_m, p.bounds_m) for p in placed):
            raise SpecRejected(f"that space belongs to {shown(other)}", code=RefusalCode.SPACE_TAKEN)
    mass = sum(p.volume_m3 * grid.materials[p.material].density_kg_m3 for p in placed)
    if mass > budget.max_mass_kg:
        message = f"too heavy: {mass:.0f} kg, the limit is {budget.max_mass_kg:g} kg"
        raise SpecRejected(message, code=RefusalCode.OVER_BUDGET)
    return footprint, float(mass)


def _occupies(grid: MaterialGrid, placed: tuple[Primitive, ...]) -> Mask:
    """Refuse an object that would overlap a solid cell, or that covers no cell at this spacing; else the cells it
    makes solid, read-only. Each primitive's full-grid mask is made, read and dropped in turn, so no more than one
    mask and the union are held at once. Overlap among the object's own primitives is allowed: the solid is read
    before anything is painted."""
    solid = grid.solid
    union = np.zeros(grid.shape, dtype=np.bool_)
    for p in placed:
        mask = p.mask(grid)
        if (mask & solid).any():
            raise SpecRejected("that space is occupied", code=RefusalCode.SPACE_TAKEN)
        union |= mask
    if not union.any():
        message = "the object is smaller than one cell at this resolution, or outside the world"
        raise SpecRejected(message, code=RefusalCode.TOO_SMALL)
    union.flags.writeable = False
    return union


def judge(grid: MaterialGrid, action: Imagine, budget: Budget) -> Judged:
    """The world's one judgement of an imagined object (CLAUDE.md: imagined objects enter only through it), or
    SpecRejected. It writes nothing, so it serves both stage 2, inside the tick's window, and `validate`, on any grid
    at rest. Its order is the order `place` always judged in: the counts, the name against the world's (and room for
    one more region, which Topology would otherwise refuse inside the window and so abort the tick), the materials,
    then extent, ownership and mass from authored geometry (no cell allocated), and occupancy last, from the cells."""
    _within_budget({"name": action.name, "primitives": action.primitives}, budget)
    clash = next((r for r in grid.regions if entity_key(r) == entity_key(action.name)), None)
    if clash is not None:  # by Maxim's name rule, checked before anything is painted
        raise SpecRejected(f"something called {shown(clash)} already exists", code=RefusalCode.NAME_TAKEN)
    if len(grid.regions) >= cells.MAX_REGION_ID:  # Topology would refuse its name inside the window (round 1 E2, T1)
        message = f"this world holds as many regions as it can ({cells.MAX_REGION_ID})"
        raise SpecRejected(message, code=RefusalCode.OUT_OF_RANGE)
    placed = action.placed
    _materials(grid, placed)
    footprint, mass = _within_world_rules(grid, placed, budget)
    return Judged(action.name, placed, footprint, mass, _occupies(grid, placed))


def requests(grid: MaterialGrid, judged: Judged) -> Iterator[topology.Request]:
    """A judged object as Topology requests (sim_core.md §5.1): each primitive painted in the spec's order, so where
    two overlap the later one's material is the cell's, then the union `judge` made named as one solid region
    (imagined objects are never air). Each mask is made as it is painted, so the batch never holds every primitive's
    mask at once. It judges nothing: `judge` has."""
    for p in judged.placed:
        yield topology.Paint(p.mask(grid), p.material)
    yield topology.NameRegion(judged.name, judged.cells, judged.footprint, solid=True)


def solid_cells(judged: Judged) -> Mask:
    """The cells a judged object would make solid, read-only: the union `requests` names (`judge` made it)."""
    return judged.cells


def validate(grid: MaterialGrid, spec: object, origin_m: object, budget: Budget) -> float:
    """Whether ``grid``'s world would accept the imagined object, without changing it: its mass in kg, or SpecRejected
    with its code and field. Stage 1 then `judge`, the grid's one judgement, which stage 2 makes too before it refuses
    burying a resting item or a standing body (`body.stage2.room_for`, O262: a fresh grid holds neither); at a world's
    budget (`ActionLimits.imagine`), the verdict is the one a record gets in that world. The spec generator's scorer
    reads its verdicts on a fresh grid, at the game data's budget."""
    return judge(grid, parse(spec, origin_m, budget), budget).mass_kg
