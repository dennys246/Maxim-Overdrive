"""Limits: how much one action may ask of the world (``ActionLimits``), and how much fuel the whole world may hold
(``WorldLimits``, fire_solid §1.3). The types and their formats; ``simcore.adapters.loaders`` reads the files."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from types import MappingProxyType

from simcore.core.imagination import BUDGET, Budget
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, Nested, Real, Schema, Whole

_POSITIVE = Real(lo=0.0, lo_open=True)
_MRAD = Whole(1, 4000)  # a gaze ceiling, at most a little past pi in either direction (bodies.md §3.3)
# The file groups the limits by the action they bound; ActionLimits holds them flat.
SECTIONS: Mapping[str, Schema] = MappingProxyType({
    # tile §3.2: the sphere-era kindle's ceiling, which each torch's own maxima are intersected with at stage 2
    "kindle": Schema((
        Field("max_power_w", _POSITIVE, units="W"),
        Field("max_duration_s", _POSITIVE, units="s"),
        Field("min_radius_m", _POSITIVE, units="m"),
    )),
    "strike": Schema((
        Field("max_energy_j", _POSITIVE, units="J"),
        *(Field(n, _POSITIVE, units="m") for n in ("min_sigma_m", "max_sigma_m", "default_sigma_m")),
    )),
    "gaze": Schema((Field("max_yaw_mrad", _MRAD, units="mrad"), Field("max_pitch_mrad", _MRAD, units="mrad"))),
})  # fmt: skip
_FLAT = Schema(tuple(f for section in SECTIONS.values() for f in section.fields))
_V0_REFUSED = "action limits v0 had no imagine: section; v1 holds the imagination budget (O178 Q5)"
_V1_REFUSED = "action limits v1 bounded ignite, which vocabulary v1 retires; v2 bounds kindle and gaze (tile §3.2)"
# v2 (tile §3.2): kindle's and gaze's ceilings, ignite's gone; v1 was the imagination budget's (O178 Q5). The budget is
# one entry for every actor until a host passes an actor's (boundaries §12 item 4).
ACTION_LIMITS = Format(
    "action limits",
    2,
    Schema((*(Field(n, Nested(s)) for n, s in SECTIONS.items()), Field("imagine", Nested(BUDGET)))),
    refused={0: _V0_REFUSED, 1: _V1_REFUSED},
)


@dataclass(frozen=True)
class ActionLimits:
    """How much one action may ask of the world (``data/world/actions.yaml``).

    These are physics-safety ceilings, not what a body can do: a body's capability (its reach, what it holds) is
    stage 2's, intersected with these (boundaries §6.1 rule 3). They are world config, not server config, because the
    simulation enforces them and a replay needs the same values, which makes them engine mechanism (boundaries §8.2).
    ``imagine`` is what one imagined object may cost, the one budget every stage 2 in this world judges against
    (boundaries §12 item 4). The minimum radius and width are at least the coarsest verification grid's cell (0.2 m),
    so no action lands in a single cell at one spacing and spreads at another. They don't make fires or
    near-threshold strikes agree across spacings: both diverge today (docs/known_gaps.md, each held by a strict red
    gate).
    """

    max_power_w: float
    max_duration_s: float
    min_radius_m: float
    max_energy_j: float
    min_sigma_m: float
    max_sigma_m: float
    default_sigma_m: float
    max_yaw_mrad: int
    max_pitch_mrad: int
    imagine: Budget

    def __post_init__(self) -> None:
        flat = {name: value for name, value in asdict(self).items() if name != "imagine"}  # a Budget checks itself
        for name, value in _FLAT.check(flat, "action limit").items():
            object.__setattr__(self, name, value)
        if type(self.imagine) is not Budget:  # a validated Budget, never a mapping a caller hoped would pass
            raise TypeError(f"imagine must be a Budget, got {type(self.imagine).__name__}")
        if not self.min_sigma_m <= self.default_sigma_m <= self.max_sigma_m:
            raise Refused(
                "strike's default_sigma_m must lie between its minimum and maximum",
                code=RefusalCode.OUT_OF_RANGE,
                field="default_sigma_m",
            )

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> ActionLimits:
        """The limits from a document ``ACTION_LIMITS`` has read, its action sections flattened, its budget built."""
        flat: dict[str, float] = {}
        for section in SECTIONS:
            flat.update(doc[section])  # type: ignore[call-overload]  # each section is a Nested read
        return cls(**flat, imagine=Budget(**doc["imagine"]))  # type: ignore[arg-type]  # a Nested read of BUDGET


# fire_solid §1.3's world limits, checked before allocation by scene build and imagine (6.0b). The bounds are validity
# bounds; the values, in data/world/limits.yaml, are provisional until 6.1 measures the solid under B5. Structure's
# limits (subcell_solids §3.1) arrive with S1, in a later version.
_COUNT = Whole(1, 2**31 - 1)
FUEL_LIMITS = Schema((
    Field("max_objects", _COUNT, units="objects"),
    Field("max_segments", _COUNT, units="segments"),
    Field("max_padded_nodes", _COUNT, units="nodes"),
    Field("max_surface_m2", Real(lo=0.0, lo_open=True, hi=1e9), units="m2"),
    # the contact bound is what an object's geometry would need at this spacing, one number at every tier (Wire S10)
    Field("contact_spacing_m", Real(lo=0.0, lo_open=True, hi=1.0), units="m"),
    # a slab recipe whose minimum thickness is at or below this is refused (torch_pilot §3, §10)
    Field("min_slab_thickness_m", Real(lo=0.0, lo_open=True, hi=1.0), units="m"),
))  # fmt: skip
WORLD_LIMITS = Format(
    "world limits",
    0,
    Schema((Field("fuel", Nested(FUEL_LIMITS)),), reserved={"structure": "structure's limits arrive with S1"}),
)


@dataclass(frozen=True)
class WorldLimits:
    """How much fuel the whole world may hold (``data/world/limits.yaml``; fire_solid §1.3). World config, not server
    config: the simulation refuses past them and a replay needs the same values (realtime_lanes_coop §2.2)."""

    max_objects: int
    max_segments: int
    max_padded_nodes: int
    max_surface_m2: float
    contact_spacing_m: float
    min_slab_thickness_m: float

    def __post_init__(self) -> None:
        for name, value in FUEL_LIMITS.check(asdict(self), "world limit").items():
            object.__setattr__(self, name, value)

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> WorldLimits:
        """The limits from a document ``WORLD_LIMITS`` has read."""
        return cls(**doc["fuel"])  # type: ignore[arg-type]  # a Nested read of FUEL_LIMITS
