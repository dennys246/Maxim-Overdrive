"""The law tuple and its orchestrator (`docs/design/sim_core.md` §5, §5.1, §8): which laws run, in what order, at
what cadence, and Topology applying each law's world edits per batch. Not a law: it imports the laws, and no law
imports it.

The tuple is fixed: ``(damage.loads, heat, damage.thermal)``. Loads resolve per record, right after their record's
stage 2; heat then thermal damage run per substep, each substep's edits applied after the law that asked for them.

`Physics` is one simulation's orchestrator: the tuple, each law's state (its caches, built here at construction), the
stability bound's cache, and the work tally. The orchestrator holds every law's writer token
(`simcore.core.writers.claim`) and runs each law's step narrowed to it, reading only the law's declared ``reads``; a
law never narrows itself, and holds no token to narrow with.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator, Sequence
from contextlib import AbstractContextManager
from dataclasses import replace
from typing import Protocol

from simcore.core import damage, heat, topology
from simcore.core.exposure import Exposure, Source
from simcore.core.fields import FIELDS, LAW_NAMES, STORE, FieldSpec, requests_of
from simcore.core.geometry import Point
from simcore.core.grid import MaterialGrid
from simcore.core.law import (
    STATELESS,
    Cadence,
    Changes,
    HeldFor,
    Law,
    LawInputs,
    LawState,
    Load,
    LoadEffect,
    StoreDraft,
    StoreReader,
)
from simcore.core.stepping import substep_loop
from simcore.core.work import Work
from simcore.core.writers import UndeclaredWriter, WriterToken, claim

DEFAULT_LAWS: tuple[Law, ...] = (damage.LOADS, heat.HEAT, damage.THERMAL)

# The cadences the orchestrator runs today. per_tick runs at sem_stimuli.md §4.1's step 3, the slot 5b's body laws fill
# (5a's SEM half); per_physics_step joins with 6.1's solid, and a tuple holding one is refused rather than never run.
_RUN = (Cadence.PER_RECORD, Cadence.PER_TICK, Cadence.PER_SUBSTEP)

_TOKENS = {name: claim(name) for name in LAW_NAMES}
_STORE_TOKEN = claim(STORE)  # the body store's window: narrowed here, to one per-tick law at a time (O195)
POINTS = "body_points"


class UnstableAtTick(RuntimeError):
    """A per-tick law whose stable step is under the tick it takes whole: a programming or data error."""


class StoreWindow(StoreDraft, Protocol):
    """The body store's open window as its token's holder narrows it (`simcore.core.body.store.PointsDraft`)."""

    def narrow(self, token: object, writer: str, *, reads: Iterable[str]) -> AbstractContextManager[None]: ...


# A token goes to the registered law object itself, never to whatever carries its name (PR 2 delta, SF-1 and D1): an
# impostor named "damage.thermal" gets no token, so it writes nothing. A reordered tuple of the same objects still runs.
_REGISTERED: dict[str, Law] = {law.name: law for law in DEFAULT_LAWS}


def check_laws(laws: Sequence[Law], fields: Sequence[FieldSpec] = FIELDS) -> None:
    """Refuse a law tuple the registry doesn't agree with: a repeated name, a law that declares no reads, a law that
    writes outside the cells unless it is a per-tick law writing ``body_points`` fields (under the store token, O195), a
    law whose ``writes`` aren't exactly the fields the registry declares it a writer of, store reads beyond
    ``body_points``, by a law that writes none of them, or leaving out a row it writes (O269), a bound that reads beyond
    ``reads``, or a cadence nothing runs yet. ``fields`` is the registry the simulation assembled (sim_core.md §6). A
    programming error, never untrusted input. Refused here, once, so a law is refused alike on every tick."""
    names = [law.name for law in laws]
    if len(set(names)) != len(names):
        raise ValueError(f"a law tuple names each law once, got {names}")
    cells = {f.name for f in fields if f.container == "cells"}
    points = {f.name for f in fields if f.container == POINTS}
    for law in laws:
        if law.reads is None:  # only Topology reads anything; a law declares what it reads (PR 2 delta, D1)
            raise ValueError(f"{law.name} declares no reads; a law names the fields it reads")
        outside = set(law.writes) - cells
        if outside and (law.cadence is not Cadence.PER_TICK or outside - points):
            message = f"{law.name} writes {sorted(outside)}: outside the cells only a per-tick law writes body_points"
            raise ValueError(message)
        declared = {f.name for f in fields if law.name in f.writers}
        if set(law.writes) != declared:
            message = f"{law.name} writes {sorted(law.writes)}, but the field registry declares {sorted(declared)}"
            raise ValueError(message)
        _check_store_reads(law, points)
        if not set(law.bound_reads) <= set(law.reads or ()):
            raise ValueError(f"{law.name}'s bound reads {sorted(law.bound_reads)}, beyond its reads")
        if law.cadence not in _RUN:
            raise ValueError(f"{law.name} runs {law.cadence.value}, a cadence nothing runs yet")


def _check_store_reads(law: Law, points: set[str]) -> None:
    """Refuse store reads beyond ``body_points``, store reads by a law that writes none of them, and a store law
    whose ``store_reads`` leave out a row it writes: it reads what it writes, so it would raise `UndeclaredRead`
    on the first tick with an actor rather than here (O269)."""
    writes = set(law.writes) & points
    if not set(law.store_reads) <= (points if writes else set()):
        message = f"{law.name}'s store reads {sorted(law.store_reads)}: only a store law reads body_points fields"
        raise ValueError(message)
    if not writes <= set(law.store_reads):
        message = f"{law.name} writes {sorted(writes)}, but its store reads {sorted(law.store_reads)} leave them out"
        raise ValueError(message)


check_laws(DEFAULT_LAWS)


def run_law(grid: MaterialGrid, law: Law, dt_s: float, inputs: LawInputs, *, state: LawState) -> tuple[Changes, int]:
    """One law's one step, as itself, then its world edits applied by Topology as one batch, inside the window.
    Returns its changes and the cells Topology destroyed. Only the registered law object holds its token: anything
    else, a same-named impostor included, runs as no writer and writes nothing."""
    changes = _step_law(grid, law, dt_s, inputs, state=state)
    return changes, topology.apply(grid, changes.requests) if changes.requests else 0  # no requests, no batch


def _step_law(grid: MaterialGrid, law: Law, dt_s: float, inputs: LawInputs, *, state: LawState) -> Changes:
    """One law's one step, as itself, its world edits returned as requests, not applied."""
    token = _TOKENS[law.name] if _REGISTERED.get(law.name) is law else None
    return _step_with(grid, law, token, dt_s, inputs, state=state)


def _run_as(grid: MaterialGrid, law: Law, dt_s: float, inputs: LawInputs) -> tuple[Changes, int]:
    """Run ``law`` holding the token its name registers: the tests' way to write a law's field the way a law does.
    The ownership scan holds this name to physics.py in ``src/``, so shipped code can't reach it."""
    changes = _step_with(grid, law, _TOKENS.get(law.name), dt_s, inputs, state=STATELESS)
    return changes, topology.apply(grid, changes.requests) if changes.requests else 0


def _step_with(
    grid: MaterialGrid, law: Law, token: WriterToken | None, dt_s: float, inputs: LawInputs, *, state: LawState
) -> Changes:
    if law.reads is None:  # only Topology reads anything; a law declares what it reads (PR 2 delta, D1)
        raise ValueError(f"{law.name} declares no reads; a law names the fields it reads")
    with grid.as_writer(token, reads=law.reads):
        return _declared(law, law.step(grid, dt_s, inputs, state))


def _declared(law: Law, changes: Changes) -> Changes:
    """``changes``, refused unless each request is of a kind the registry lets ``law`` hand Topology (O195)."""
    undeclared = sorted({topology.kind_of(r) for r in changes.requests} - set(requests_of(law.name)))
    if undeclared:
        raise UndeclaredWriter(f"{law.name} requests {undeclared} of Topology, which the field registry doesn't list")
    return changes


def _one_batch(requests: Iterable[topology.Request], changes: Sequence[Changes]) -> Iterator[topology.Request]:
    """A record's stage-2 requests, then each per-record law's, in that order: one batch, made as it is applied."""
    yield from requests
    for c in changes:
        yield from c.requests


class Physics:
    """One simulation's orchestrator: its law tuple, each law's state, the bound cache and the work tally."""

    def __init__(self, grid: MaterialGrid, laws: Sequence[Law] = DEFAULT_LAWS, *, fields: Sequence[FieldSpec] = FIELDS):
        check_laws(laws, fields)
        self._store_laws = frozenset(
            law.name for law in laws if set(law.writes) & {f.name for f in fields if f.container == POINTS}
        )
        self._grid, self._laws = grid, tuple(laws)
        self._states: dict[str, LawState] = {law.name: law.new_state(grid) for law in self._laws}
        self._bounds: dict[
            str, tuple[tuple[tuple[int, int], ...], float]
        ] = {}  # per law: its bound_reads' versions, the bound
        self.work = Work()

    def group(self, cadence: Cadence) -> tuple[Law, ...]:
        return tuple(law for law in self._laws if law.cadence is cadence)

    def start_tick(self) -> Work:
        """A fresh tally for the tick about to run: the orchestrator and the simulation add to it (§10)."""
        self.work = Work()
        return self.work

    def warm(self, sources: Sequence[Source]) -> None:
        """Bring every cache to the state: each law's state holds what ``sources`` need at the grid's versions, and
        each per-substep law's bound is known (sim_core.md §2, §7). Run at the end of each tick that opened a window,
        where its builds count in the tick's work, and at rest after construction and after a rollback, where they
        count in no tick: so a run, a retried tick and a replay from a loaded state count the same work."""
        for law in self._laws:
            with self._grid.reading(reads=law.reads):
                self._states[law.name].warm(self._grid, sources)
        self.bound(self.group(Cadence.PER_SUBSTEP))

    def resolve_loads(self, loads: Sequence[Load], requests: Iterable[topology.Request] = ()) -> tuple[LoadEffect, ...]:
        """Resolve one record's loads, inside the window, and apply its batch (sim_core.md §5.1: one record's apply,
        its stage 2 and its loads, is one batch): the per-record laws run in tuple order on the state the record found,
        then Topology applies ``requests`` (its stage 2's) and every law's world edits after them, in that order, as
        one batch. Returns each load's effect, in the order the loads came."""
        inputs = LawInputs(loads=tuple(loads))
        changes = [
            _step_law(self._grid, law, 0.0, inputs, state=self._states[law.name])
            for law in self.group(Cadence.PER_RECORD)
        ]
        destroyed = topology.apply(self._grid, _one_batch(requests, changes))
        effects = tuple(e for c in changes for e in c.effects)
        predicted = sum(e.destroyed_cells for e in effects)
        if destroyed != predicted:  # the effects report what Topology did, so the two counts are one fact
            raise RuntimeError(f"the loads reported {predicted} destroyed cells, but Topology destroyed {destroyed}")
        return effects

    def run_tick(
        self,
        seconds: float,
        *,
        cells: bool,
        tick: int = 0,
        store: StoreWindow | None = None,
        held: StoreReader | None = None,
    ) -> None:
        """Step each per-tick law once over the tick, in tuple order, inside the window (``sem_stimuli.md`` §4.1's step
        3: after the records apply, before physics). Each counts one substep. It moves no clock. Its input contract is
        `LawInputs`' per-tick one: no ``prepare``, the tick, and for a law writing ``body_points`` the store's window
        narrowed to it under the store token (O195) and the held store as its `HeldFor`, on every tick, a cell window or
        none; any other law is handed neither (O269). A law that writes cells runs as itself in the cell window; without
        ``cells`` it writes no cell. Each is held stable at ``seconds``: a per-tick law takes the whole tick as one
        step, so a bound below it raises (`UnstableAtTick`) rather than run unstable."""
        inputs = LawInputs(tick=tick, store=store, held=held)
        blind = replace(inputs, store=None, held=None)  # a law that writes no body field reads no body row (O269)
        for law in self.group(Cadence.PER_TICK):
            state = self._states[law.name]
            self._check_stable(law, state, seconds)
            if law.name in self._store_laws:
                if store is None:
                    raise RuntimeError(f"{law.name} writes the body store: run_tick needs the store's window")
                view = None if held is None else HeldFor(held, law.name, frozenset(law.store_reads))
                own = replace(inputs, held=view)
                with store.narrow(_STORE_TOKEN, law.name, reads=law.store_reads), self._grid.reading(reads=law.reads):
                    _declared(law, law.step(self._grid, seconds, own, state))
            elif cells:
                run_law(self._grid, law, seconds, blind, state=state)
            else:  # no cell window this tick, so the law writes no cell and requests nothing (O195)
                with self._grid.reading(reads=law.reads):
                    _declared(law, law.step(self._grid, seconds, blind, state))
        group = self.group(Cadence.PER_TICK)
        for law in group:
            self.work.substeps[law.name] += 1
            if law.name not in self._store_laws:  # a store law steps bodies, not cells (§10)
                self.work.cell_substeps[law.name] += math.prod(self._grid.shape)

    def _check_stable(self, law: Law, state: LawState, seconds: float) -> None:
        with self._grid.reading(reads=law.bound_reads):
            bound = law.stable_dt(self._grid, state)
        if bound < seconds:
            raise UnstableAtTick(f"{law.name} is stable to {bound:g} s, under the {seconds:g} s tick it steps")

    def bound(self, group: Sequence[Law]) -> float:
        """The tightest stable step of ``group`` now, each law's bound cached on its ``bound_reads``' versions."""
        return min((self._law_bound(law) for law in group), default=math.inf)

    def _law_bound(self, law: Law) -> float:
        key = tuple(self._grid.field_version(name) for name in law.bound_reads)
        cached = self._bounds.get(law.name)
        if cached is not None and cached[0] == key:
            return cached[1]
        with self._grid.reading(reads=law.bound_reads):  # a bound that reads more would be served stale
            value = law.stable_dt(self._grid, self._states[law.name])
        self._bounds[law.name] = (key, value)
        self.work.stable_dt_evaluations += 1
        return value

    def run(self, seconds: float, *, refine: int, exposure: Exposure) -> int:
        """Advance the per-substep laws by ``seconds`` as one fixed physics step (sim_core.md §8; ``refine`` is
        ``SimConfig.substep_refine``), inside the window. Returns the substeps taken. It moves no clock.

        Each law's ``prepare`` runs on the first substep and after one whose batches edited the world (a destroyed
        cell is air, and a fire heats solids), when the stability bound is rechecked too (§5)."""
        if seconds <= 0:
            return 0
        group = self.group(Cadence.PER_SUBSTEP)
        inputs: dict[str, LawInputs] = {}

        def once(dt: float, refresh: bool) -> bool:
            if refresh:
                inputs.update({law.name: self._prepare(law, exposure) for law in group})
            before = self._grid.topology_version
            for law in group:
                run_law(self._grid, law, dt, inputs[law.name], state=self._states[law.name])
            return self._grid.topology_version != before  # an edit moves the bound and where sources deposit

        taken = substep_loop(seconds, refine, lambda: self.bound(group), once)
        self._count(group, taken)
        return taken

    def _prepare(self, law: Law, exposure: Exposure) -> LawInputs:
        with self._grid.reading(reads=law.reads):
            prepared = law.prepare(self._grid, self._states[law.name], exposure)
        self.work.power_field_builds += prepared.power_w is not None
        return prepared

    def _count(self, group: Sequence[Law], taken: int) -> None:
        self.work.physics_steps += 1
        for law in group:
            self.work.substeps[law.name] += taken
            self.work.cell_substeps[law.name] += taken * math.prod(self._grid.shape)

    def builds(self) -> dict[str, int]:
        """Every law cache's builds so far, as ``law/cache`` (§10): the tally reads the change over a tick."""
        return {f"{name}/{cache}": n for name, state in self._states.items() for cache, n in state.builds().items()}


def strike(grid: MaterialGrid, point_m: Point, energy_j: float, sigma_m: float) -> LoadEffect:
    """One strike resolved as a record's only load, inside the window, by a fresh orchestrator: the tests' way to
    strike a bare grid. Shipped strikes go through `Simulation.step`."""
    (effect,) = Physics(grid).resolve_loads((Load("strike", point_m, energy_j, sigma_m),))
    return effect
