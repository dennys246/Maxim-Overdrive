"""The simulation (step 5a, `docs/design/sim_core.md`): an integer clock that runs one tick per `step`.

`Simulation` is the world's one owner of time and of the write window. A tick applies its records in the log's key
order, each record's loads resolved right after its stage 2, then runs physics on physics ticks, all in one window:
a tick that raises before the window commits changes nothing, its source exposure included. It publishes one frame
at the tick's end when the tick applied a record or ran physics, stamped with the tick (§4). Every tick's report
carries its per-tick digest (§9), and a checkpoint taken between ticks restores at its own tick (§2).

What a simulation is (its spacing, truth constants, law tuple, digest scheme, field registry and imagination budget)
is its `identity`, which an intent log's header records (`docs/design/boundaries.md` §6.3), so a replay compares the
log with the simulation actually built rather than with a description of it.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass
from types import MappingProxyType

from simcore.core import fields
from simcore.core.applier import Applier, Outcome
from simcore.core.body import motion
from simcore.core.body.digest_rows import members as body_members
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.needs.run import laws as need_laws
from simcore.core.body.part import BodiesPart
from simcore.core.body.paths import check_placements
from simcore.core.body.spec import BODY_INSTANCE
from simcore.core.body.store import SKIN
from simcore.core.body.tissue import Tissue
from simcore.core.body.world import BodyContent, BodySnapshot, BodyState, Event
from simcore.core.checkpoint import Checkpoint, take
from simcore.core.config import T3, SimConfig
from simcore.core.digest import digest
from simcore.core.exposure import SourceExposure
from simcore.core.frames import CellFrame, Frame, FrameFeed, FrameView
from simcore.core.fuel import FuelSnapshot, FuelStore
from simcore.core.fuel_catalogue import FuelCatalogue
from simcore.core.geometry import whole_micrometres
from simcore.core.inputs import Identity, WorldDocuments, WorldInputs, build
from simcore.core.intents import LogRecord, Record
from simcore.core.law import Cadence, Law
from simcore.core.limits import ActionLimits
from simcore.core.lines import AgentFailed, AgentReady
from simcore.core.materials import MaterialTable
from simcore.core.physics import DEFAULT_LAWS, Physics
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Scene
from simcore.core.stimuli.lanes import LaneKey, Row, check_rows, lane_digest, lane_key
from simcore.core.tick_digest import PER_TICK, SCHEME, Member, StateDigest, outcome_row
from simcore.core.walk import NAVIGATION
from simcore.core.work import Work, WorkCounters
from simcore.core.world import World
from simcore.core.world_limits import WorldLimits

# T3 and SimConfig live in simcore.core.config; callers have always taken them from here.
__all__ = ["T3", "Clock", "SimConfig", "Simulation", "TickReport"]


@dataclass(frozen=True)
class TickReport:
    """What one tick did (sim_core.md §4): its records' outcomes in key order (each with its loads' effects), whether
    physics ran, its substeps, the work counters (§10) and the tick's digest (§9, ``sha256/raw-3``, 32 bytes).
    Host-side: never a stimulus."""

    tick: int
    outcomes: tuple[Outcome, ...]
    physics: bool
    substeps: int
    work: WorkCounters
    digest: bytes
    lanes: tuple[tuple[str, bytes], ...] = ()  # each row lane's digest by name, in name order (sem_stimuli.md §5)
    ledger: Mapping[int, Mapping[str, float]] = MappingProxyType({})  # the `bodies` terms it booked (bodies.md §8.2)


class Clock:
    """The integer tick (sim_core.md §2, §3). Only `Simulation.step` moves it."""

    def __init__(self, tick: int = 1) -> None:
        self._tick = tick  # tick 0 is construction, so a new world's first step runs tick 1

    @property
    def tick(self) -> int:
        return self._tick

    def advance(self) -> None:
        self._tick += 1


class Simulation:
    """The world's one owner of time and of its write window. `step` runs exactly one tick (sim_core.md §4)."""

    def __init__(
        self,
        world: World,
        *,
        config: SimConfig,
        needs: NeedRegistry,
        laws: Sequence[Law] = DEFAULT_LAWS,
        rows: Sequence[Row] = (),
        body: BodyContent | None = None,
    ) -> None:
        """A simulation of the authored ``world`` at tick 0, published as frame 0, as `from_scene` builds it. A state
        from later in a run enters only through `restore`, at its own tick (sim_core.md §2), so cells that are not a new
        world's (`MaterialGrid.authored`) are refused here. ``needs`` is the need registry (bodies.md §8.2): the
        shipped needs, or a test's; its laws step after ``laws`` and its fields join the registry."""
        if not world.grid.authored:
            raise ValueError("these cells are not a new world's: a state from later in a run enters through restore")
        exposure = SourceExposure(world.sources, tick=1)  # construction's sources stand from tick 1
        state = BodyState(body if body is not None else BodyContent(), needs=needs)  # the scene's items, no body yet
        check_placements(state.content, state.navigation.solids(world.grid))
        frame0 = Frame(CellFrame.of(world.grid, 0, tick=0, time_us=0), _part(state, ()))
        self._adopt(world, config, laws, rows, tick=1, exposure=exposure, first=frame0, body=state, needs=needs)

    @classmethod
    def restore(
        cls,
        checkpoint: Checkpoint,
        *,
        laws: Sequence[Law] = DEFAULT_LAWS,
        documents: WorldDocuments | None = None,
        rows: Sequence[Row] = (),
    ) -> Simulation:
        """The simulation of ``checkpoint`` at its own tick (sim_core.md §2): its first frame is the frame the run last
        published, republished as it was, so an observer reads what it read in the live run; its next `step` runs the
        tick the run would have. A checkpoint whose parts disagree is refused, and the state's member digests are
        recomputed and must equal the checkpoint's, or nothing is adopted. It inherits the identity of what its run was
        built from (`Checkpoint.named`), so a later segment's header names the run's documents, never the caller's.
        Given ``documents``, they are checked against it, every one, and refused (``content_mismatch``) unless they
        are the run's (O152; step 6c delta round, Architecture D1)."""
        checkpoint.check()
        if documents is not None:
            _check_documents(build(documents, tick_us=checkpoint.config.tick_us), checkpoint)
        if not isinstance(checkpoint.bodies, BodySnapshot):  # the checkpoint carries it without reading it
            raise TypeError(f"a checkpoint's bodies are a BodySnapshot, got {type(checkpoint.bodies).__name__}")
        sim = cls.__new__(cls)
        cls._adopt(  # the class initialising its own new instance, as __init__ would
            sim,
            checkpoint.world(),
            checkpoint.config,
            laws,
            rows,
            tick=checkpoint.tick,
            exposure=checkpoint.exposure(),
            first=checkpoint.frame,
            members=checkpoint.members,
            named=checkpoint.named,
            body=BodyState.restored(checkpoint.bodies),
            needs=checkpoint.bodies.needs,  # the run's: the checkpoint carries them
        )
        return sim

    def _adopt(
        self,
        world: World,
        config: SimConfig,
        laws: Sequence[Law],
        rows: Sequence[Row],
        *,
        tick: int,
        exposure: SourceExposure,
        first: Frame,
        body: BodyState,
        needs: NeedRegistry,
        members: tuple[Member, ...] | None = None,
        named: Identity | None = None,
    ) -> None:
        """Become the one simulation of ``world``, whose next tick is ``tick``, with ``first`` as its latest frame
        (frame 0 for an authored world). The orchestrator is built over the world's own grid, so the two can't
        disagree; every cache and member digest is built eagerly, at rest, counted in no tick (§2, §9); and the cells
        are adopted once everything that can refuse has run, so a construction or restore that raised leaves them free
        and no other simulation can own them."""
        self._world, self._config, self._exposure, self._body = world, config, exposure, body
        self._events: tuple[Event, ...] = ()  # the last tick's bodies-part events, published with its frame
        self._booked: Mapping[int, Mapping[str, float]] = MappingProxyType({})  # the last window's ledger terms
        if needs.tick_us != config.tick_us:
            raise ValueError(f"the need registry is at {needs.tick_us} us a tick, this world at {config.tick_us}")
        self._needs, self._fields = needs, (*fields.FIELDS, *needs.fields)
        self._laws = (*laws, *_body_laws(body.content, needs))
        self._physics = physics = Physics(world.grid, self._laws, fields=self._fields)  # checks them
        ticking = [law for law in self._laws if law.cadence is Cadence.PER_TICK]
        points = {f.name for f in self._fields if f.container == "body_points"}
        self._ticking, self._ticking_store = _ticking_kinds(ticking, points)
        cells = {f.name for f in fields.cell_fields()}  # and copies the cells only for one that edits them (O195)
        self._ticking_cells = any(cells & set(law.writes) or fields.requests_of(law.name) for law in ticking)
        check_rows(rows)
        self._rows = tuple(sorted(rows, key=lambda row: row.name))  # a lane's place is its name's (§5)
        self._named = named  # its inputs' identity, when built from its documents
        self._applier = Applier(world, tick_us=config.tick_us)
        self._clock = Clock(tick)
        self._feed = FrameFeed(first)
        self._frames = FrameView(self._feed)
        self._digest = StateDigest()
        self._digest.update(world.grid, exposure, body_members(body), tick=tick - 1, records=())  # the last tick's end
        if members is not None and self._state_members() != members:
            raise ValueError("the checkpoint's state does not match its digests (sim_core.md §9)")
        physics.warm(exposure.values())
        world.grid.adopt()  # last

    @classmethod
    def from_scene(
        cls,
        scene: Scene,
        materials: MaterialTable,
        *,
        dx_m: float,
        config: SimConfig,
        limits: ActionLimits,
        needs: NeedRegistry,
        laws: Sequence[Law] = DEFAULT_LAWS,
        rows: Sequence[Row] = (),
        body: BodyContent | None = None,
    ) -> Simulation:
        """The scene voxelized at ``dx_m``, published as frame 0. Tick 0 is construction: it runs no physics.
        ``laws`` is the law tuple (§5), the default in shipped play; the splitting bar runs it reversed (§11 bar 3).
        ``body`` is what bodies and items are made from (none: no body can join, and the scene places no item).
        The world holds no fuel store, so a scene with fuel entries raises TypeError (`from_documents` builds one
        from the documents' catalogue). Every law's caches are built here, eagerly, at rest (§2)."""
        world = _constructed(scene, materials, dx_m=dx_m, limits=limits, catalogue=None)
        return cls(world, config=config, needs=needs, laws=laws, rows=rows, body=body)

    @classmethod
    def from_documents(
        cls,
        documents: WorldDocuments,
        *,
        dx_m: float,
        config: SimConfig,
        needs: NeedRegistry,
        laws: Sequence[Law] = DEFAULT_LAWS,
        rows: Sequence[Row] = (),
    ) -> Simulation:
        """The world ``documents`` describe, each read and built by `inputs.build`, voxelized at ``dx_m`` as
        `from_scene` builds it, and carrying their identity: how a host, which never reaches the scene build
        (boundaries.md §2.2), makes a world an intent log can name."""
        inputs = build(documents, tick_us=config.tick_us)
        world = _constructed(
            inputs.scene, inputs.materials, dx_m=dx_m, limits=inputs.limits, catalogue=inputs.catalogue
        )
        sim = cls(world, config=config, needs=needs, laws=laws, rows=rows, body=inputs.body)
        cls._name(sim, inputs.identity)  # the class naming its own new instance
        return sim

    def _name(self, identity: Identity) -> None:
        self._named = identity

    @property
    def identity(self) -> dict[str, object]:
        """What this simulation is, as an intent log's header records it (boundaries.md §6.3): its scene and content
        (its documents', `inputs.build`), the grid spacing in whole micrometres, the truth constants, the law tuple in
        order, the tick digest's scheme, and digests of the field registry and of its world's imagination budget. A
        simulation built without its documents (`from_scene`, or `restore` without them) has none."""
        if self._named is None:
            raise ValueError("a simulation built without its documents has no identity a log can name")
        registry = {
            "fields": [asdict(f) for f in self._fields],
            "inputs": [asdict(i) for i in fields.INPUTS],
            **self._needs.document(),  # the need and coupling files (§6.3): the registry they join (bodies.md §8.2)
        }
        return {
            **self._named.document(),
            "dx_um": whole_micrometres(self._world.grid.dx, "dx_m"),
            "config": asdict(self._config),
            "laws": [{"name": w.name, "version": w.version, "cadence": w.cadence.value} for w in self._laws],
            "tick_digest": SCHEME,
            "registry": digest(registry),
            "budget": digest(asdict(self._world.limits.imagine)),
            "body_instance": BODY_INSTANCE.version,
            "navigation": digest(NAVIGATION),
        }

    @property
    def lanes(self) -> tuple[LaneKey, ...]:
        """Each row lane's key, in name order (``sem_stimuli.md`` §5): none in a world built with no rows."""
        return tuple(lane_key(row, self._laws) for row in self._rows)

    @property
    def tick(self) -> int:
        """The tick the next `step` runs."""
        return self._clock.tick

    @property
    def last_actor_id(self) -> int:
        """The highest ``actor_id`` a join has used, applied or refused: a host seeds its id counter from it at
        construction and restore (boundaries.md §6.2)."""
        return self._body.bodies.last_actor_id

    @property
    def config(self) -> SimConfig:
        return self._config

    @property
    def limits(self) -> ActionLimits:
        """What one action may ask (stage 1 parses against these)."""
        return self._world.limits

    @property
    def frames(self) -> FrameView:
        """The latest published frame (§4), and no way to publish one."""
        return self._frames

    def checkpoint(self) -> Checkpoint:
        """The state at rest before the next tick (sim_core.md §2), for `restore`. Its member digests are hashed from
        this state and must equal the live run's own: a state its digest doesn't reflect (a write between ticks, which
        nothing shipped makes since every input is a record, but a test's grid edit can) would restore to a run that
        counts other work on its next ticks than this one, so it is refused until the next tick (delta DD1). Hashing
        here touches none of this simulation's digests or counters."""
        fresh = StateDigest()
        fresh.rest(self._world.grid, self._exposure, body_members(self._body))
        if fresh.members() != self._state_members():
            raise ValueError("the state changed since the last tick ended: take a checkpoint after the next tick")
        return take(
            self._world,
            self._exposure,
            tick=self._clock.tick,
            config=self._config,
            frame=self._feed.latest,
            members=fresh.members(),
            named=self._named,
            bodies=self._body.snapshot(),
        )

    def _state_members(self) -> tuple[Member, ...]:
        return tuple(m for m in self._digest.members() if m.name not in PER_TICK)

    def step(self, records: Iterable[Record]) -> TickReport:
        """Run one tick: apply its records in key order, then the per-tick laws, then physics if it is a physics tick,
        in one window (``sem_stimuli.md`` §4.1). It runs on any of ``sim_core.md`` §4's four causes, else is quiet.

        The batch is read once and checked whole before any of it applies, so a bad batch raises ``ValueError`` and
        changes nothing, and a one-shot iterable loses no record. A tick that raises before its window commits changes
        nothing either: the window rolls back, its caches are rebuilt at rest for the state it left, and the clock and
        the exposure move only after it commits. A publication that raises comes after the commit and the clock: the
        tick stands, with no frame and no report, so a retry can't apply its records twice. A host that logs from the
        report would miss that tick; PR 4b's log must cover it (its checklist row)."""
        tick, batch = self._clock.tick, tuple(records)
        self._check_batch(tick, batch)
        physics = tick % self._config.physics_every == 0
        runs = bool(batch) or physics or self._ticking or self._store_due() or self._busy(tick)  # O282's causes
        work = self._physics.start_tick()
        before = self._physics.builds()
        planned = self._body.navigation.tally.planning()
        outcomes: tuple[Outcome, ...] = ()
        substeps = 0
        if runs:
            try:
                outcomes, substeps, lanes = self._run(tick, batch, physics=physics, work=work)
            except BaseException:
                # The window rolled back. A cell window's rollback is counted, so no field version it reached recurs; a
                # tick of fires alone moved none. Either way the caches still hold what it built: bring them back to
                # the restored state at rest, so a retry counts the work an uninterrupted run counts (§7, §10).
                self._physics.warm(self._exposure.values())
                self._digest.rest(self._world.grid, self._exposure, body_members(self._body))  # at rest, no tick (§9)
                raise
        after = self._physics.builds()
        work.rebuilds.update({name: n - before.get(name, 0) for name, n in after.items()})
        work.planning.update({name: n - planned[name] for name, n in self._body.navigation.tally.planning().items()})
        self._clock.advance()
        digest = self._tick_digest(tick, batch, outcomes, work)
        if runs:  # a tick that ran publishes; a quiet one has no window and no frame (tile_and_client.md §4)
            self._publish(tick, work)
        else:
            lanes = self._lane_digests()  # at rest: the state the last tick left
        # A quiet tick books nothing. No difference today (3b round-1 Executor N4, an equivalent mutant): a quiet
        # tick follows only a window that booked nothing, as rows make cause (3) run and a leave drops its rows
        # before the laws book. Kept so the report states its own contract, not O282's quiet-tick causes.
        booked = self._booked if runs else MappingProxyType({})
        return TickReport(tick, outcomes, physics, substeps, work.reading(), digest, lanes, booked)

    def _store_due(self) -> bool:
        """O282 (3): a per-tick store law is due this tick and its store holds a row."""
        return self._ticking_store and bool(self._body.points.actors())

    def _busy(self, tick: int) -> bool:
        """O282 (4): the store's declared busy predicate (a body moves, a pilot ends, an item or a body rests)."""
        return self._body.busy(tick, self._world.grid.topology_version)

    def _tick_digest(self, tick: int, batch: tuple[Record, ...], outcomes: tuple[Outcome, ...], work: Work) -> bytes:
        """The digest of the state ``tick`` left (§9), rehashing only the members it moved, every byte counted."""
        grid = self._world.grid
        rows = [outcome_row(i, o, _lifecycle(r)) for i, (r, o) in enumerate(zip(batch, outcomes, strict=True))]
        work.digest_bytes_hashed += self._digest.update(
            grid, self._exposure, body_members(self._body), tick=tick, records=rows
        )
        hashed = self._digest.tick_digest(tick, grid.topology_version)
        work.digest_bytes_hashed += hashed.nbytes
        return hashed.member.digest

    def _run(
        self, tick: int, batch: tuple[Record, ...], *, physics: bool, work: Work
    ) -> tuple[tuple[Outcome, ...], int, tuple[tuple[str, bytes], ...]]:
        """The tick's window (``sem_stimuli.md`` §4.1): step 1 applies the records, step 2 moves the bodies, then the
        tick's exposure, the per-tick laws and the physics step on a physics tick. A strike, physics or a per-tick law
        that writes a cell field needs the cells; a tick of fires, douses and bodies, or of per-tick laws that write
        none, holds the window without copying a cell (O195). The body drafts become the state only once the window
        has committed, as the sources do."""
        exposure, substeps, copied = self._exposure.copy(), 0, self._world.grid.cells_copied
        cells = physics or self._ticking_cells or any(_edits_cells(r) for r in batch)
        grid = self._world.grid
        with self._world.writing(cells=cells) as sources:
            work.windows_opened += cells
            resolve = self._physics.resolve_loads
            t = self._body.start(tick, tick_us=self._config.tick_us, grid=grid)
            outcomes = tuple(self._applier.apply_record(r, t, sources=sources, resolve=resolve) for r in batch)
            motion.step(t, sources)  # step 2: bodies move, items rest, expired pilots end
            exposure.end_tick(tick, sources)
            held = t.points.found()  # other needs' fields and plant inputs as the tick found them (§4.1, O263 R1)
            self._physics.run_tick(self._config.tick_seconds, cells=cells, tick=tick, store=t.points, held=held)
            lanes = self._lane_digests()  # §4.1's step 4: what the tick's stimuli read, before physics
            if physics:
                substeps = self._physics.run(
                    self._config.physics_seconds, refine=self._config.substep_refine, exposure=exposure.step(tick)
                )
            self._physics.warm(exposure.values())  # the caches follow the state the tick ends in (§7)
            t.points.check()  # last, inside the window: a refused store rolls the whole tick back
        self._exposure = exposure  # only once the window committed
        self._body.commit(t)
        self._events = tuple(t.events)
        self._booked = MappingProxyType({a: MappingProxyType(terms) for a, terms in sorted(t.points.booked.items())})
        work.cells_copied += self._world.grid.cells_copied - copied  # open, views, revocations and commit
        return outcomes, substeps, lanes

    def _lane_digests(self) -> tuple[tuple[str, bytes], ...]:
        """Each row lane's digest of the state now, in name order, each row reading only what it declares."""
        grid, found = self._world.grid, []
        for row in self._rows:
            with grid.reading(reads=row.reads):
                found.append((row.name, lane_digest(row, row.values(grid))))
        return tuple(found)

    def _publish(self, tick: int, work: Work) -> None:
        sequence = self._feed.latest.sequence + 1
        cells = CellFrame.of(self._world.grid, sequence, tick=tick, time_us=tick * self._config.tick_us)
        self._feed.publish(Frame(cells, _part(self._body, self._events)))
        work.frames_published += 1

    def _check_batch(self, tick: int, batch: tuple[object, ...]) -> None:
        records: list[Record] = []
        for r in batch:
            if not isinstance(r, Record):
                raise ValueError(f"step takes records and lines, got {type(r).__name__}")
            if r.apply_tick != tick:
                raise ValueError(f"a record for tick {r.apply_tick} reached tick {tick}")
            if isinstance(r, LogRecord) and r.apply_us >= self._config.tick_us:
                raise ValueError(f"apply_us {r.apply_us} is not within a {self._config.tick_us} us tick")
            records.append(r)
        ids = [(r.actor_id, r.seq) for r in records if isinstance(r, LogRecord)]  # a line is no intent (DD-S1)
        if len(set(ids)) != len(ids):
            raise ValueError("a batch repeats an (actor_id, seq), the intent id receipts carry (boundaries.md §6.1)")
        keys = [r.key for r in records]
        if any(keys[i + 1] <= keys[i] for i in range(len(keys) - 1)):
            raise ValueError("records must be in strictly increasing key order (boundaries.md §6.2)")


def _constructed(
    scene: Scene, materials: MaterialTable, *, dx_m: float, limits: ActionLimits, catalogue: FuelCatalogue | None
) -> World:
    """Construction (tick 0): the scene painted and its fuel inserted in one batch, into a store built from
    ``catalogue``, whose draft commits only after construction's window has, so a scene the build refuses leaves no
    store behind (fire_solid §1.4). Without a catalogue the world has no store."""
    if catalogue is None:
        return World(scene.build(materials, dx_m=dx_m), limits=limits)
    store = FuelStore.of(catalogue)
    draft = store.draft()
    grid = scene.build(materials, dx_m=dx_m, catalogue=catalogue, fuel=draft)
    store.commit(draft)
    return World(grid, limits=limits, fuel=store)


def _check_documents(inputs: WorldInputs, checkpoint: Checkpoint) -> None:
    """Refuse ``inputs`` unless they are the documents ``checkpoint``'s run was built from: every entry of its
    identity, the material table and action limits its world holds, and the fuel store's shape the catalogue gives
    (its world limits and density columns; its tables are the digest's to check)."""
    if checkpoint.named is None:
        raise Refused("the checkpoint's run was built without its documents", code=RefusalCode.CONTENT_MISMATCH)
    differ = inputs.identity.differences(checkpoint.named)
    if dict(inputs.materials.by_name) != dict(checkpoint.materials.by_name) or inputs.limits != checkpoint.limits:
        differ = differ or ["material table or action limits"]
    if not _fuel_fits(inputs.catalogue, checkpoint.fuel):
        differ = differ or ["fuel store"]
    if differ:
        raise Refused(
            f"the documents are not the checkpoint's run's: {', '.join(differ)}", code=RefusalCode.CONTENT_MISMATCH
        )


def _fuel_fits(catalogue: FuelCatalogue, fuel: FuelSnapshot | None) -> bool:
    """Whether ``fuel`` is a store ``catalogue`` builds (`FuelStore.of`, their one holder): present, with its world
    limits and density columns. Anything not of those exact types is no such store, refused before any comparison
    could raise (review Td1); a field forged past its own type's constructor is the loader's (Td2)."""
    if not (
        type(fuel) is FuelSnapshot
        and type(fuel.limits) is WorldLimits
        and type(fuel.components) is tuple
        and all(type(c) is str for c in fuel.components)
    ):
        return False
    built = FuelStore.of(catalogue).snapshot()
    return fuel.limits == built.limits and fuel.components == built.components


def _edits_cells(record: Record) -> bool:
    return isinstance(record, LogRecord) and record.params.edits_cells


def _lifecycle(record: Record) -> tuple[int, int] | None:
    """A lifecycle line's ``actor_id`` and reason number, as digest member 5 carries them (O221 R3)."""
    return (record.actor_id, record.reason_number) if isinstance(record, AgentReady | AgentFailed) else None


def _part(body: BodyState, events: Sequence[Event]) -> BodiesPart:
    return BodiesPart.of(body, events)


def _ticking_kinds(ticking: Sequence[Law], points: set[str]) -> tuple[bool, bool]:
    """O282: whether a per-tick law with no store makes every tick run, and whether a store law (tissue, a need, a
    coupling: it writes only ``body_points`` fields) is due every tick, running one while its store holds a row. A law
    that writes both kinds is refused as the world is built, since O282 classes a law by one (AD-10)."""
    if mixed := sorted(law.name for law in ticking if set(law.writes) & points and set(law.writes) - points):
        raise ValueError(f"per-tick laws {mixed} write both body_points fields and others: O282 classes a law by one")
    return any(not set(law.writes) & points for law in ticking), any(set(law.writes) & points for law in ticking)


def _body_laws(content: BodyContent, needs: NeedRegistry) -> tuple[Law, ...]:
    """§4.1's step 3: the tissue law over the world's archetypes and reservoir, landing every registered exchange into
    its skin, then the needs and couplings. Both number the archetypes alike, from 1 as a body's row holds them."""
    archetypes = tuple(content.archetypes.values())
    tissue = Tissue(archetypes, content.reservoir, needs.exchanges_into(SKIN))
    initials = {f"{n.name}.{x}": e.initial for n in needs.needs for x, e in n.file.exchanges.items()}
    tissue.check_joins(initials, needs.tick_us / 1_000_000)
    return (tissue, *need_laws(needs, archetypes=archetypes))
