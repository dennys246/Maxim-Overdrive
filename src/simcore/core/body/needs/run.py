"""The need laws and couplings as per-tick laws (`bodies.md` §8.2; `sem_stimuli.md` §4.1's step 3, after the body laws):
how the registry's needs join the law tuple, need order then couplings.

Each steps one body at a time, in ascending ``actor_id`` and at that body's own shape (`sem_stimuli.md` §7.2: stacking
bodies moved a value by 1 ulp). A need law adds each effector's value times the tick to its running sum every tick and,
on its cadence's ticks (``tick % every == 0``), steps its module's plant over the part of the period the body lived (a
joiner's first period is shorter, O263 R1) with each effector's mean over it, then its stand-in from what the plant
left, then resets the sums (§8.2: a cadence-N law reads a per-tick input as its integral). Plant and stand-in are each
handed only their part of the file (O263 R3). It reads other needs' fields and its plant inputs as the tick found them
(``LawInputs.held``; a body joined this tick, as its join set them) and body laws' fields as step 3 left them, so need
order changes no result. A store outside its bounds after the plant, or a command outside its range after the
stand-in, is an engine error and raises (§8.2, §6.4). A coupling runs
after every need law, on its own cadence, reading stores as the need laws left them and writing its plant inputs.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from simcore.core.body.need_files import Range
from simcore.core.body.needs.module import Array, ControlStep, CouplingStep, PlantStep
from simcore.core.body.needs.registry import (
    PERIOD,
    SUM,
    Coupling,
    Need,
    NeedRegistry,
    coupling_name,
    field_name,
    law_name,
)
from simcore.core.body.spec import Archetype
from simcore.core.body.store import StoreBoundExceeded
from simcore.core.exposure import Exposure
from simcore.core.grid import MaterialGrid
from simcore.core.law import STATELESS, Cadence, Changes, Law, LawInputs, LawState, StoreDraft, StoreReader
from simcore.core.readonly import frozen
from simcore.core.refusals import RefusalCode, Refused


class EffectorOutOfRange(RuntimeError):
    """A stand-in set a command outside its effector's range, the ceiling `regulate` is held to (bodies.md §6.4): an
    engine error, never input."""


@dataclass(frozen=True)
class _PerTick:
    """What every store law shares: no cells read, no cache, no stability bound of its own below the tick."""

    @property
    def version(self) -> int:
        raise NotImplementedError

    @property
    def cadence(self) -> Cadence:
        return Cadence.PER_TICK

    @property
    def reads(self) -> tuple[str, ...]:
        return ()  # no cell field: what it reads of the store, the store's window holds

    @property
    def bound_reads(self) -> tuple[str, ...]:
        return ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        raise RuntimeError("a per-tick law is given no prepared inputs (LawInputs' per-tick contract)")

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf  # the linear law clamps at its bound, so it is stable at any step; a stiff law states its own


@dataclass(frozen=True)
class NeedLaw(_PerTick):
    """A registered need as a per-tick law: its name is ``need/<need>``, its writes its own fields."""

    need: Need
    others: frozenset[str]  # every other need's field: read as held at the tick's start
    archetypes: Sequence[Archetype]  # the world's, by 1-based number as a body's row holds it (as tissue's)
    sensed: frozenset[str]  # every perceivable field: all the stand-in is handed (O278)

    @property
    def name(self) -> str:
        return law_name(self.need.name)

    @property
    def version(self) -> int:
        return self.need.module.version

    @property
    def writes(self) -> tuple[str, ...]:
        f, n = self.need.file, self.need.name
        own = [field_name(n, s) for s in f.stores]
        for e in f.effectors:
            own += [field_name(n, e), field_name(n, e, SUM)]
        return (*own, field_name(n, *PERIOD), *(field_name(n, x) for x in f.exchanges))

    @property
    def store_reads(self) -> tuple[str, ...]:
        """Its own fields, each read before it is written; its module's reads; its plant inputs, as held (O269)."""
        plant = (field_name(self.need.name, p) for p in self.need.file.plant_inputs)
        return tuple(sorted({*self.writes, *self.need.module.reads, *plant}))

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        store, held = _store(inputs)
        due = inputs.tick % self.need.every == 0
        for actor in store.actors():
            sums, ticks = self._accumulate(store, actor, dt_s)
            if due:  # ``held`` holds a joiner too, at its join's values (`PointsDraft.found`, O263 R1)
                self._step_body(store, held, actor, sums, ticks, period=float(ticks[0]) * dt_s)
        return Changes()

    def _accumulate(self, store: StoreDraft, actor: int, dt_s: float) -> tuple[dict[str, Array], Array]:
        """Add this tick to the body's running sums and to the ticks it has lived of the period."""
        ticks = store.writable(field_name(self.need.name, *PERIOD), actor)
        ticks += 1.0
        sums = {}
        for e in self.need.file.effectors:
            total = store.writable(field_name(self.need.name, e, SUM), actor)
            total += store.read(field_name(self.need.name, e), actor) * dt_s
            sums[e] = total
        return sums, ticks

    def _step_body(
        self,
        store: StoreDraft,
        held: StoreReader,
        actor: int,
        sums: Mapping[str, Array],
        ticks: Array,
        *,
        period: float,
    ) -> None:
        """Step the plant over the part of the period the body lived (a joiner's first is shorter: O263 R1), then
        the stand-in from what the plant left, then reset the period's sums."""
        n, f, module = self.need.name, self.need.file, self.need.module
        reads = {r: frozen((held if r in self.others else store).read(r, actor)) for r in module.reads}
        stores = {s: store.writable(field_name(n, s), actor) for s in f.stores}
        means = {e: float(total[0]) / period for e, total in sums.items()}
        plant = {p: float(held.read(field_name(n, p), actor)[0]) for p in f.plant_inputs}
        exchanges = {x: store.writable(field_name(n, x), actor) for x in f.exchanges}
        body = self.archetypes[store.archetype(actor) - 1]
        booked: dict[str, float] = {}
        module.plant(
            PlantStep(
                dt_s=period,
                specs=f.stores,
                params=f.params,
                stores=stores,
                means=means,
                plant=plant,
                reads=reads,
                exchanges=exchanges,
                body=body,
                booked=booked,
            )
        )
        for term, joules in sorted(booked.items()):
            store.book(term, actor, joules)
        self._check(actor, stores, {s: spec.bounds for s, spec in f.stores.items()}, "store", StoreBoundExceeded)
        self._control(store, held, actor)
        for total in sums.values():
            total[:] = 0.0
        ticks[:] = 0.0

    def _control(self, store: StoreDraft, held: StoreReader, actor: int) -> None:
        """The stand-in, from the perceivable part of the store as this tick's step 3 leaves it (O278): what an agent
        reads in tick T's frame, its command first obeyed by T+1's plant, as an agent's is (O277 amendment 6, D3).
        Another need's field is read as held, as the plant reads it, so the needs' order never shows; each read comes
        from the source the plant has just read it from, so it is there."""
        n, f, module = self.need.name, self.need.file, self.need.module
        source = {r: held if r in self.others else store for r in module.reads}
        stores = {s: frozen(store.read(field_name(n, s), actor)) for s in f.stores if field_name(n, s) in self.sensed}
        reads = {r: frozen(source[r].read(r, actor)) for r in module.reads if r in self.sensed}
        effectors = {e: store.writable(field_name(n, e), actor) for e in f.effectors}
        ranges = {e: spec.range for e, spec in f.effectors.items()}
        module.control(ControlStep(stand_in=f.stand_in, ranges=ranges, stores=stores, reads=reads, effectors=effectors))
        self._check(actor, effectors, ranges, "effector", EffectorOutOfRange)

    def _check(
        self, actor: int, values: Mapping[str, Array], ranges: Mapping[str, Range], kind: str, error: type[Exception]
    ) -> None:
        """A store past its bounds after the plant, or a command past its range after the stand-in, is an engine
        error and raises (bodies.md §8.2, §6.4)."""
        for name, value in values.items():
            r = ranges[name]
            if not (np.all(value >= r.lo) and np.all(value <= r.hi)):
                where = f"need {self.need.name}'s {kind} {name}"
                raise error(f"{where} left [{r.lo:g}, {r.hi:g}] for actor {actor}: {value}")


@dataclass(frozen=True)
class CouplingLaw(_PerTick):
    """A registered coupling as a per-tick law, ``coupling/<name>``, after every need law."""

    coupling: Coupling

    @property
    def name(self) -> str:
        return coupling_name(self.coupling.name)

    @property
    def version(self) -> int:
        return self.coupling.module.version

    @property
    def writes(self) -> tuple[str, ...]:
        return tuple(self.coupling.module.writes)

    @property
    def store_reads(self) -> tuple[str, ...]:
        """Its module's reads and its writes, each handed to the module as it stands (O269)."""
        module = self.coupling.module
        return tuple(sorted({*module.reads, *module.writes}))

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        store, _ = _store(inputs)
        if inputs.tick % self.coupling.every:
            return Changes()
        module = self.coupling.module
        for actor in store.actors():
            reads = {r: store.read(r, actor) for r in module.reads}
            writes = {w: store.writable(w, actor) for w in module.writes}
            module.step(
                CouplingStep(dt_s=self.coupling.every * dt_s, file=self.coupling.file, reads=reads, writes=writes)
            )
        return Changes()


def laws(registry: NeedRegistry, *, archetypes: Sequence[Archetype]) -> tuple[Law, ...]:
    """The registry's laws in §4.1's order: each need's in need order, then each coupling's by name. ``archetypes``
    are the world's, numbered from 1 as a body's row holds them."""
    _stable_at_their_periods(registry, archetypes)
    fields_of = {n.name: {f.name for f in registry.fields if f.name.startswith(f"{n.name}.")} for n in registry.needs}
    sensed = frozenset(f.name for f in registry.fields if f.perceivable)
    need_laws = tuple(
        NeedLaw(n, frozenset().union(*(v for k, v in fields_of.items() if k != n.name)), tuple(archetypes), sensed)
        for n in registry.needs
    )
    return (*need_laws, *(CouplingLaw(c) for c in registry.couplings))


def _stable_at_their_periods(registry: NeedRegistry, archetypes: Sequence[Archetype]) -> None:
    """Refuse, as the world is built, a need whose period is longer than its plant is stable at for any of the
    world's archetypes (code round P-2): an unstable coupling would diverge with no refusal at load."""
    for need in registry.needs:
        period = need.every * registry.tick_us / 1_000_000
        for body in archetypes:
            stable = need.module.stable_period_s(need.file, body)
            if period > stable:
                message = (f"need {need.name}'s period {period:g} s is over the {stable:g} s its plant is stable at "
                           f"for archetype {body.name}")  # fmt: skip
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="cadence_s")


def _store(inputs: LawInputs) -> tuple[StoreDraft, StoreReader]:
    if inputs.store is None or inputs.held is None:
        raise RuntimeError("a store law runs with the store's window and the store as the tick found it")
    return inputs.store, inputs.held
