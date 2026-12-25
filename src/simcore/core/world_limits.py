"""How much fuel the whole world may hold (``WorldLimits``, fire_solid §1.3): the type and its format;
``simcore.adapters.loaders`` reads the file. Kept apart from ``simcore.core.limits``, whose action limits hold the
imagination budget: through that module, every fuel module imported imagination, the scene and Topology, a cycle back
to the fuel store."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass

from simcore.core.schema import Field, Format, Nested, Real, Schema, Whole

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
