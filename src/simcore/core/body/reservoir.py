"""The tissue reservoir (`bodies.md` §8.2; O277 C4): the fixed ambient every skin point exchanges heat with in Phase 1
(PH2-S1), world data in ``data/world/tissue.yaml``. Its air temperature T_a and convective coefficient h_c are read
here, by their format, and named in a log's header like every other world document (`boundaries.md` §6.3), so a
change to either is a content change replay refuses by name.

The reservoir is a boundary of the bodies' energy, not a cell: what a body gives it or takes from it is booked in the
`bodies` ledger as a boundary outflow, which no cell receives (O274 amendment 2).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.body.spec import BODY_PROVENANCE
from simcore.core.schema import Field, Format, Real, Schema

CELSIUS_ZERO_K = 273.15

TISSUE = Format(
    "tissue reservoir",
    1,
    Schema(
        (
            # validity bounds, not tunables: a reservoir a body can stand in, and a still-to-forced-air coefficient
            Field("air_k", Real(173.15, 373.15), units="K", provenance=BODY_PROVENANCE),
            Field("h_c_w_m2_k", Real(0.0, 200.0, lo_open=True), units="W/(m2 K)", provenance=BODY_PROVENANCE),
        )
    ),
)


@dataclass(frozen=True)
class Reservoir:
    """The fixed ambient a body's skin exchanges with: its air temperature and its convective coefficient."""

    air_k: float
    h_c_w_m2_k: float

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> Reservoir:
        """A reservoir from a document ``TISSUE`` read; only that reader's output is taken."""
        return cls(air_k=float(doc["air_k"]), h_c_w_m2_k=float(doc["h_c_w_m2_k"]))  # type: ignore[arg-type]
