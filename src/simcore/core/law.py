"""What a law is (`docs/design/sim_core.md` §5): its name, version, cadence, the fields it reads and writes, and one
`step`. Not a law itself: the laws (`heat`, `damage`) import this, and no law imports another (§5.1, held by the
`laws-independent` import contract), so what two laws share lives here.

A law's state is its caches (sim_core.md §7): made at construction (`new_state`), handed to its `prepare`,
`stable_dt` and `step`, and brought to the state by `warm` at each tick's end and at rest after construction or a
rolled-back tick. A law holds no state of its own, so one
law object serves every simulation.

A law writes only as itself, and never narrows itself: the orchestrator runs `step` narrowed to the law's token
(`simcore.core.physics.run_law`), so the window refuses a read of a field outside `reads` and a write to a field the
registry doesn't list the law as a writer of (`simcore.core.fields`), and revokes the law's writable arrays when its
step ends. World edits are requests in `Changes`, which Topology applies per batch (`simcore.core.topology`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

import numpy as np
import numpy.typing as npt

from simcore.core.checks import finite_real, finite_vector
from simcore.core.exposure import Exposure, Source
from simcore.core.geometry import Field, Point
from simcore.core.grid import MaterialGrid
from simcore.core.topology import Request
from simcore.core.writers import UndeclaredRead


class Cadence(StrEnum):
    """When a law runs (§5). The orchestrator runs the groups in this order; tuple order orders a law within one."""

    PER_RECORD = "per_record"
    PER_TICK = "per_tick"
    PER_PHYSICS_STEP = "per_physics_step"
    PER_SUBSTEP = "per_substep"


@dataclass(frozen=True)
class Load:
    """One mechanical load an input put into the world (§5.1): a strike's energy, width and point. Damage resolves
    every load kind; a later kind (ballistic, chemical) is a new ``kind`` with its resolver inside damage."""

    kind: str
    point_m: Point
    energy_j: float
    sigma_m: float

    def __post_init__(self) -> None:
        # Physical validity where a load is made, whoever makes it (the applier's limits are gameplay's, checked
        # earlier): a finite point, a finite non-negative energy and a finite positive width.
        object.__setattr__(self, "point_m", finite_vector(self.point_m, 3, f"a {self.kind}'s point_m"))
        energy_j = finite_real(self.energy_j, f"a {self.kind}'s energy_j")
        sigma_m = finite_real(self.sigma_m, f"a {self.kind}'s sigma_m")
        if energy_j < 0 or sigma_m <= 0:
            message = f"a {self.kind} needs non-negative energy and positive sigma, got {energy_j!r} J, {sigma_m!r} m"
            raise ValueError(message)
        object.__setattr__(self, "energy_j", energy_j)
        object.__setattr__(self, "sigma_m", sigma_m)


@dataclass(frozen=True)
class LoadEffect:
    """What one resolved load did, for its record's outcome."""

    destroyed_cells: int
    destroyed_volume_m3: float
    absorbed_j: float


class StoreReader(Protocol):
    """The body store as a per-tick law reads it (`simcore.core.body.store`, behind ``body-protected``, so a law sees
    only this): each actor's row of a ``body_points`` field, read-only, actors in ascending ``actor_id``; whether an
    actor has a row of a field yet (a joiner has none of a body law's until that law makes it); and the actor's
    archetype, by its 1-based number, the content a body law's constants come from."""

    def actors(self) -> tuple[int, ...]: ...

    def read(self, field: str, actor_id: int) -> npt.NDArray[np.float64]: ...

    def has(self, field: str, actor_id: int) -> bool: ...

    def archetype(self, actor_id: int) -> int: ...


class StoreDraft(StoreReader, Protocol):
    """The store's open window as the narrowed per-tick law writes it (sem_stimuli.md §7.1, O195): a row, or a
    joiner's first row of a field the applier doesn't write; and the `bodies` ledger's terms, booked as the law moves
    heat across a body's boundary (bodies.md §8.2)."""

    def writable(self, field: str, actor_id: int) -> npt.NDArray[np.float64]: ...

    def create(self, field: str, actor_id: int, points: int) -> npt.NDArray[np.float64]: ...

    def book(self, term: str, actor_id: int, joules: float) -> None: ...


@dataclass(frozen=True)
class HeldFor:
    """The store as the tick found it (``LawInputs.held``), as one law may read it: only the rows of the fields its
    ``store_reads`` declares (O269), so a read it didn't declare raises rather than go unseen by its lanes' keys. The
    store it wraps is private, so a law reaching round the view fails ruff SLF001 (review round 1, EX-6)."""

    _held: StoreReader
    law: str
    fields: frozenset[str]

    def actors(self) -> tuple[int, ...]:
        return self._held.actors()

    def read(self, field: str, actor_id: int) -> npt.NDArray[np.float64]:
        if field not in self.fields:
            raise UndeclaredRead(f"{self.law} read {field!r} as held, which its store_reads don't declare (O269)")
        return self._held.read(field, actor_id)

    def has(self, field: str, actor_id: int) -> bool:
        return self._held.has(field, actor_id)

    def archetype(self, actor_id: int) -> int:
        return self._held.archetype(actor_id)


@dataclass(frozen=True)
class LawInputs:
    """A step's inputs: the heat sources' power per cell (heat resolves sources), and the loads (damage resolves).

    **A per-tick law's input contract** (sem_stimuli.md §4.1's step 3; O195): no ``prepare`` and no power field; the
    tick it steps, the store's open window narrowed to it (``store``, its writes) and the store as the tick found it
    (``held``: other needs' fields and its plant inputs, so need order changes no result). Cells it reads at rest, or
    in the tick's cell window."""

    power_w: Field | None = None
    loads: tuple[Load, ...] = ()
    tick: int = 0
    store: StoreDraft | None = None
    held: StoreReader | None = None


@dataclass(frozen=True)
class Changes:
    """What a law's step asks of the rest of the tick: world-edit requests for Topology, and per-load effects."""

    requests: tuple[Request, ...] = ()
    effects: tuple[LoadEffect, ...] = ()


class LawState(Protocol):
    """A law's caches for one simulation (sim_core.md §7): each a function of the state it was built from."""

    def builds(self) -> Mapping[str, int]:
        """How many times each cache has been built, by cache name: a work counter (sim_core.md §10)."""
        ...

    def warm(self, grid: MaterialGrid, sources: Sequence[Source]) -> None:
        """Hold exactly what the state needs: the entries for ``sources`` (every value the step can still deposit)
        at the grid's current versions (§7). Run at a tick's end and at rest after construction or a rollback, so a
        cache's contents, and the builds a tick counts, are a function of state."""
        ...


class Stateless:
    """The state of a law that caches nothing."""

    def builds(self) -> Mapping[str, int]:
        return {}

    def warm(self, grid: MaterialGrid, sources: Sequence[Source]) -> None:
        return None


STATELESS = Stateless()


class Law(Protocol):
    """A member of the declared law tuple (§5), whatever its cadence."""

    @property
    def name(self) -> str: ...

    @property
    def version(self) -> int: ...

    @property
    def cadence(self) -> Cadence: ...

    @property
    def reads(self) -> tuple[str, ...]: ...

    @property
    def writes(self) -> tuple[str, ...]: ...

    @property
    def bound_reads(self) -> tuple[str, ...]:
        """The fields `stable_dt` reads, a declared subset of ``reads``: the orchestrator caches the bound on their
        versions (sim_core.md §5, §7), so a bound that reads anything else would be served stale."""
        ...

    @property
    def store_reads(self) -> tuple[str, ...]:
        """The ``body_points`` fields whose rows this law's step reads, from the store's window or as held, its own
        writes included where it reads a row before writing it, as ``reads`` is for cells (sim_core.md §5, O269):
        the store refuses any other read while narrowed to the law, and a lane's producers close over these as over
        ``reads`` (sem_stimuli.md §5). Empty for a law that writes no ``body_points`` field."""
        ...

    def new_state(self, grid: MaterialGrid) -> LawState:
        """This law's caches for ``grid``, built at construction, at rest."""
        ...

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        """A per-substep law's inputs for the substeps until the next refresh, inside the window: every
        order-sensitive reduction is here (sim_core.md §5). ``exposure`` is the step's source shares (§3)."""
        ...

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        """The longest stable step for this law on the grid as it stands, in seconds; infinity if unconditional.
        Reads only ``bound_reads``."""
        ...

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        """Advance this law by ``dt_s`` (or resolve its inputs, for a per-record law), inside the window."""
        ...
