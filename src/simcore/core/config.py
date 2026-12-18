"""The truth constants (`docs/design/sim_core.md` §3; `tile_and_client.md` §6.1, T3): `SimConfig`, a frozen value
built in code, which the simulation runs under, a checkpoint carries and 6c's log header hashes."""

from __future__ import annotations

from dataclasses import dataclass

from simcore.core.checks import whole_number
from simcore.core.refusals import RefusalCode, Refused


def _positive(value: object, what: str) -> int:
    n = whole_number(value, what)
    if n < 1:
        raise Refused(f"{what} must be at least 1, got {n}", code=RefusalCode.OUT_OF_RANGE)
    return n


@dataclass(frozen=True)
class SimConfig:
    """The truth constants (tile_and_client.md §6.1, T3; sim_core.md §3): a tick's length in world microseconds, how
    many ticks one physics step covers, and `substep_refine`, the factor the fixed physics step multiplies its
    stability count by (§8; 1 in shipped play, raised by tests to refine time on the shipped path). Integers, so
    nothing stores time as a float."""

    tick_us: int = 100_000
    physics_every: int = 5
    substep_refine: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "tick_us", _positive(self.tick_us, "tick_us"))  # stored as a plain int
        object.__setattr__(self, "physics_every", _positive(self.physics_every, "physics_every"))
        object.__setattr__(self, "substep_refine", _positive(self.substep_refine, "substep_refine"))

    @property
    def tick_seconds(self) -> float:
        """One tick's length, derived for the per-tick laws' float arithmetic, never stored."""
        return self.tick_us / 1_000_000

    @property
    def physics_seconds(self) -> float:
        """One physics step's length, derived for the laws' float arithmetic where it is needed, never stored."""
        return self.physics_every * self.tick_us / 1_000_000


T3 = SimConfig()
