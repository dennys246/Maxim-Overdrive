"""The law tuple, its orchestrator and Topology (sim_core.md §5, §5.1; step 5a's PR 2).

Bit-identity: the tuple must give exactly what heat with damage as its ``on_substep`` callback gave, so this file keeps
a reference copy of that path (``_reference_advance``, ``_reference_strike``: the pre-tuple code, its arithmetic
untouched, writing as construction) and compares every byte of state. The reference shares `heat.substep`, `destroy`
(through Topology) and the window with the code under test, so it checks the orchestration, not that arithmetic (Exec
NIT 6). The pre-change digests were also compared by hand on this machine (the commit message); a golden digest
isn't committed, because only the outcome class is promised across machines.
"""

from __future__ import annotations

import contextlib
import hashlib
import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest
from scipy.special import ndtr

from simcore.core import damage, fields, heat, physics, scene, topology
from simcore.core.body.store import BodiesDraft, Points, PointsDraft
from simcore.core.deposit import Deposit
from simcore.core.exposure import Exposure, standing
from simcore.core.grid import MaterialGrid
from simcore.core.intents import Ignite, Strike
from simcore.core.law import STATELESS, Cadence, Changes, LawInputs, LawState, Load, LoadEffect
from simcore.core.materials import AIR_ID
from simcore.core.scene import Box, constructing, footprint_of
from simcore.core.simulation import SimConfig, Simulation
from simcore.core.world import HeatSource, World
from simcore.core.writers import UndeclaredRead, UndeclaredWriter, WindowClosed, WriterToken, claim
from tests._cells import NO_SOURCES, destroy, paint
from tests._sim import make, no_fuel, record, world_of
from tests.conftest import FAST_SPACINGS
from tests.test_determinism import FIRE_W, LIMITS, MATERIALS, SCENE

TURNS = 30  # the reference's 6 s turns: the tuple runs them as one 6 s physics step each (_turns)
TURN_S = 6.0

fast_spacings = pytest.mark.parametrize("dx_m", FAST_SPACINGS)
CUBE = Box((0, 0, 0), (1, 1, 1), "concrete")


def _state(w: World | Simulation) -> str:
    """Every byte the next physics step depends on, as test_determinism.digest hashes it, without the clock: the
    reference has none, and the tuple's is the simulation's."""
    w = world_of(w) if isinstance(w, Simulation) else w
    h, g = hashlib.sha256(), w.grid
    for arr in (g.material, g.original_material, g.integrity, g.temperature):
        h.update(arr.tobytes())
    for name, region in g.regions.items():
        h.update(name.encode() + region.cells.tobytes() + f"{region.footprint}{region.solid}".encode())
    for name, src in w.sources.items():
        h.update(f"{name}{src.point_m}{src.radius_m}{src.power_w}".encode())
    return h.hexdigest()


def _reference_thermal_degrade(grid: MaterialGrid, dt: float) -> int:
    above = grid.materials.degrade_above[grid.material]
    excess = grid.temperature - above
    hot = grid.solid & (excess > 0)
    if not hot.any():
        return 0
    rate = grid.materials.degrade_rate[grid.material]
    grid.integrity[hot] -= (rate[hot] * dt * excess[hot] / 100.0).astype(grid.integrity.dtype)
    return destroy(grid, hot & (grid.integrity <= 0.0))


# The substep floor PR 3 removed (sim_core.md §8, §12): heat.min_substeps(dx) = ceil(0.16 / dx^2), at least 1, the
# retired rigs' 4, 16 and 64 at 0.2, 0.1 and 0.05 m. Kept here only as the reference the break is measured against.
def _retired_floor(dx_m: float) -> int:
    return max(1, math.ceil(0.16 / dx_m**2))


def _reference_advance(w: World, seconds: float) -> int:
    """The pre-tuple, pre-PR-3 World.advance: heat.step with damage.thermal_degrade as its on_substep callback, under
    the retired substep floor, its replan measured from a running float sum."""
    g = w.grid

    def power_field():  # the sources' deposit, the shipped deposit's arithmetic, standing the whole step
        return Deposit(g).power(standing(w.sources, 1), 1)

    with constructing(g):  # the reference writes as construction, through Topology's edits
        n = max(_retired_floor(g.dx), math.ceil(seconds / heat.stable_dt(g)))
        dt = seconds / n
        planned, taken, elapsed, changed = n, 0, 0.0, False
        power_w = power_field()
        while taken < planned:
            if changed:
                power_w = power_field()
                bound = heat.stable_dt(g)
                if bound < dt:
                    remaining = seconds - elapsed
                    more = math.ceil(remaining / bound)
                    dt = remaining / more
                    planned = taken + more
            dt = min(dt, seconds - elapsed)
            heat.substep(g, dt, power_w)
            changed = bool(_reference_thermal_degrade(g, dt))
            elapsed += dt
            taken += 1
    return taken


def _reference_strike(w: World, point, energy_j: float, sigma_m: float) -> tuple[int, float, float]:
    """The pre-tuple damage.strike: integrity, then the grid's own destroy, inside the world's window."""
    g = w.grid
    with constructing(g):  # the reference writes as construction, through Topology's edits
        edges = [np.arange(g.shape[a] + 1) * g.dx for a in range(3)]
        fx, fy, fz = (np.diff(ndtr((edges[a] - point[a]) / sigma_m)) for a in range(3))
        cell_energy = energy_j * fx[:, None, None] * fy[None, :, None] * fz[None, None, :]
        density = cell_energy / g.cell_volume_m3
        solid = g.solid
        fracture = g.materials.fracture[g.material]
        with np.errstate(divide="ignore", invalid="ignore"):
            loss = np.where(solid & (fracture > 0), density / fracture, 0.0)
        integrity = g.integrity
        integrity -= loss.astype(integrity.dtype)
        n = destroy(g, solid & (g.integrity <= 0.0))
        return n, n * g.cell_volume_m3, float(cell_energy[solid].sum())


def _turns(dx_m: float, refine: int) -> Simulation:
    """The tuple on the shipped path, `Simulation.step`, with the reference's 6 s turn as its physics step: two 3 s
    ticks per step, so tick 1 applies records with no physics and the fire lit then stands the whole first step."""
    config = SimConfig(tick_us=3_000_000, physics_every=2, substep_refine=refine)
    return make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS, config=config)


def _reference(dx_m: float) -> World:
    """The reference's world: the crate's fire set as the applier sets it, at the crate's authored centroid."""
    grid = SCENE.build(MATERIALS, dx_m=dx_m)
    fire = HeatSource(grid.regions["crate"].footprint.centroid_m, 0.3, FIRE_W)
    return World(grid, limits=LIMITS, sources={"fire:crate": fire}, fuel=no_fuel())


@fast_spacings
def test_the_digest_break_is_exactly_the_floor_the_law_tuple_otherwise_matches_its_callback_reference(dx_m):
    """Fire on the crate and a strike on the wall, through the tuple and through the pre-tuple, pre-PR-3 reference:
    given the retired floor's count as substep_refine, every byte agrees, every turn, and the scenario really destroys
    cells both ways (so both paths ran). On shipped data stability asks for one substep per turn (sim_core.md §8), so
    the floor's count times one is the floor's count: PR 3's digest break (§12) is the floor and nothing else.
    test_the_break_is_real shows the shipped refine of 1 does differ."""
    sim, reference = _turns(dx_m, _retired_floor(dx_m)), _reference(dx_m)
    report = sim.step(
        [
            record(Ignite(power_w=FIRE_W, radius_m=0.3), "crate", tick=1, seq=0),
            record(Strike(energy_j=2.0e7, sigma_m=0.2, point_m=None), "wall", tick=1, seq=1),
        ]
    )
    assert not report.physics
    point = reference.grid.regions["wall"].footprint.centroid_m
    expected = _reference_strike(reference, point, 2.0e7, 0.2)
    (effect,) = report.outcomes[1].effects
    assert (effect.destroyed_volume_m3, effect.absorbed_j) == expected[1:]
    assert expected[0] > 0
    assert _state(sim) == _state(reference)
    for _ in range(TURNS):
        (physics_tick,) = [r for r in (sim.step(()), sim.step(())) if r.physics]
        assert physics_tick.substeps == _reference_advance(reference, TURN_S)
        assert _state(sim) == _state(reference)
    g = world_of(sim).grid
    assert (g.original_material != AIR_ID).sum() > g.solid.sum() + expected[0]


@fast_spacings
def test_the_break_is_real(dx_m):
    """The other half of the recorded break (sim_core.md §12): at the shipped refine of 1, a 6 s step takes the one
    substep stability asks for, not the floor's 4 or 16, and the state leaves the floor's reference."""
    shipped, reference = _turns(dx_m, 1), _reference(dx_m)
    shipped.step([record(Ignite(power_w=FIRE_W, radius_m=0.3), "crate", tick=1)])
    assert shipped.step(()).substeps == 1
    assert _reference_advance(reference, TURN_S) == _retired_floor(dx_m)
    assert _state(shipped) != _state(reference)


def test_the_tuple_is_loads_heat_then_thermal_damage_at_their_cadences():
    assert [(law.name, law.cadence) for law in physics.DEFAULT_LAWS] == [
        ("damage.loads", Cadence.PER_RECORD),
        ("heat", Cadence.PER_SUBSTEP),
        ("damage.thermal", Cadence.PER_SUBSTEP),
    ]
    physics.check_laws(physics.DEFAULT_LAWS)
    assert damage.LOADS.stable_dt(_grid(), STATELESS) == damage.THERMAL.stable_dt(_grid(), STATELESS) == math.inf


@dataclass(frozen=True)
class _Law:
    name: str = "test.law"
    version: int = 1
    cadence: Cadence = Cadence.PER_SUBSTEP
    reads: tuple[str, ...] = ()
    writes: tuple[str, ...] = ()
    bound_reads: tuple[str, ...] = ()
    store_reads: tuple[str, ...] = ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        return LawInputs()

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        return Changes()


@pytest.mark.parametrize(
    ("laws", "match"),
    [
        ((heat.HEAT, heat.HEAT), "names each law once"),
        ((_Law(writes=("integrity",)),), r"writes \['integrity'\], but the field registry declares \[\]"),
        ((_Law(name="heat", writes=("integrity",)),), r"declares \['temperature'\]"),
        ((_Law(name="heat"),), r"writes \[\], but the field registry declares \['temperature'\]"),
        ((_Law(cadence=Cadence.PER_PHYSICS_STEP),), "a cadence nothing runs yet"),
        ((_Law(cadence=Cadence.PER_TICK, reads=None),), "declares no reads"),  # type: ignore[arg-type]  # X1
        (
            (_Law(cadence=Cadence.PER_TICK, writes=("contact_exchange",)),),
            r"\['contact_exchange'\]: outside the cells only a per-tick law writes body_points",
        ),
        ((_Law(reads=("material",), bound_reads=("material", "temperature")),), "bound reads .* beyond its reads"),
    ],
)
def test_a_law_tuple_the_registry_disagrees_with_is_refused(laws, match):
    with pytest.raises(ValueError, match=match):
        physics.check_laws(laws)
    with pytest.raises(ValueError, match=match):
        physics.Physics(_grid(), laws)  # refused when an orchestrator is built, before anything runs


def _grid(dx_m: float = 0.2) -> MaterialGrid:
    g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=dx_m)
    with constructing(g):
        paint(g, np.ones(g.shape, dtype=bool), "concrete")
    return g


def test_physics_over_no_time_runs_no_substep_and_counts_no_physics_step():
    g = _grid()
    orchestrator = physics.Physics(g)
    with g.writing(writer=None):
        assert orchestrator.run(0.0, refine=4, exposure=NO_SOURCES) == 0
        assert orchestrator.run(-1.0, refine=4, exposure=NO_SOURCES) == 0
    assert orchestrator.work.physics_steps == 0


# -- the write window: writers are tokens, and each law reads and writes only what it declares (B43) ---------------


@dataclass(frozen=True)
class _Plant:
    """A planted law: ``body`` runs as its step, under whatever name, reads and writes it declares."""

    body: Callable[[MaterialGrid], object]
    name: str = "heat"
    version: int = 1
    cadence: Cadence = Cadence.PER_SUBSTEP
    reads: tuple[str, ...] = ("material", "temperature")
    writes: tuple[str, ...] = ("temperature",)
    bound_reads: tuple[str, ...] = ()
    store_reads: tuple[str, ...] = ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        return LawInputs()

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        self.body(grid)
        return Changes()


def _run(g: MaterialGrid, body: Callable[[MaterialGrid], object], **declared: object) -> None:
    with g.writing(writer=None):
        physics._run_as(g, _Plant(body, **declared), 1.0, LawInputs())  # type: ignore[arg-type]


def _set(arr: np.ndarray, value: float) -> None:
    arr[0, 0, 0] = value


@pytest.mark.parametrize(
    ("body", "raises", "match"),
    [
        (lambda g: _set(g.integrity, 0.5), UndeclaredRead, "'heat' doesn't declare 'integrity'"),
        (lambda g: g.regions, UndeclaredRead, "'regions'"),
        (lambda g: g.debris, UndeclaredRead, "'debris_pool'"),  # the pool and its air fill (world_model §2)
        (lambda g: _set(g.material, 0), ValueError, "read-only"),  # Topology's field: never writable by subscript
        (lambda g: g.destroy(np.ones(g.shape, dtype=bool)), UndeclaredWriter, "only Topology applies it"),
        (lambda g: g.paint(np.ones(g.shape, dtype=bool), "wood"), UndeclaredWriter, "only Topology applies it"),
        (lambda g: setattr(g.material.flags, "writeable", True), ValueError, "WRITEABLE"),  # SF2: can't unlock
        # G3: a law edits the world itself, holding Topology's token; G4: it narrows to another writer. Neither nests.
        (lambda g: topology.apply(g, [topology.Destroy(np.ones(g.shape, dtype=bool))]), UndeclaredWriter, "nests"),
        (lambda g: g.as_writer(physics._TOKENS["damage.thermal"]).__enter__(), UndeclaredWriter, "nests"),
    ],
    ids=["read", "regions", "debris", "material", "destroy", "paint", "unlock", "g3-topology", "g4-other-law"],
)
def test_a_law_reads_and_writes_only_what_it_declares(body, raises, match):
    """Heat writes temperature; anything else it reaches for raises, and changes nothing. Proven by deleting each
    check (``Gate.require_read``, ``_EDITED_ONLY``, ``require_editor``, the read-only buffer, ``narrow``'s nesting
    refusal): each row goes green without its check."""
    g = _grid()
    before = g.integrity.copy(), g.material.copy(), g.topology_version
    with pytest.raises(raises, match=match):
        _run(g, body, reads=("material", "temperature"))
    assert np.array_equal(g.integrity, before[0])
    assert np.array_equal(g.material, before[1])
    assert g.topology_version == before[2]


def test_reading_the_debris_takes_both_its_fields():
    # `MaterialGrid.debris` hands out the pool and its air fill together, so a reader declares both: one that declares
    # the pool alone is refused the air fill (round 1, Executor SF, Wire W6).
    g = _grid()
    with pytest.raises(UndeclaredRead, match="'air_fill'"):
        _run(g, lambda grid: grid.debris, reads=("material", "temperature", "debris_pool"))
    _run(g, lambda grid: grid.debris, reads=("material", "temperature", "debris_pool", "air_fill"))


def test_a_law_writes_its_own_field_and_a_read_only_one_raises():
    g = _grid()
    _run(g, lambda grid: _set(grid.temperature, 30.0))
    assert g.temperature[0, 0, 0] == 30.0
    with pytest.raises(ValueError, match="read-only"):
        _run(g, lambda grid: _set(grid.integrity, 0.5), reads=("integrity",))
    assert g.integrity[0, 0, 0] == 1.0


def test_a_handle_kept_past_its_block_writes_nowhere_the_world_reads():
    """SF2's plant: heat keeps its temperature array, then writes it after its block, and inside thermal's block.
    Neither write lands. Proven by deleting the revocation in ``as_writer``: both land (999.0, then 777.0)."""
    g = _grid()
    kept: list[np.ndarray] = []
    with g.writing(writer=None):
        physics._run_as(g, _Plant(lambda grid: kept.append(grid.temperature)), 1.0, LawInputs())
        _set(kept[0], 999.0)
        physics._run_as(g, _Plant(lambda grid: _set(kept[0], 777.0), name="damage.thermal", writes=("integrity",)),
                        1.0, LawInputs())  # fmt: skip
        assert g.temperature[0, 0, 0] == 20.0
    assert g.temperature[0, 0, 0] == 20.0


def _writable_bases(arr: object) -> list[object]:
    """Every object reachable from ``arr`` through ``.base`` and ``.obj`` that a law could write through."""
    found: list[object] = []
    seen: set[int] = set()
    while arr is not None and id(arr) not in seen:
        seen.add(id(arr))
        if isinstance(arr, np.ndarray):
            try:
                arr.setflags(write=True)
                found.append(arr)
            except ValueError:
                pass  # can't be unlocked: what the test wants
        elif isinstance(arr, memoryview) and not arr.readonly:
            found.append(arr)
        arr = getattr(arr, "base", None) if isinstance(arr, np.ndarray) else getattr(arr, "obj", None)
    return found


@pytest.mark.parametrize("field", [f.name for f in fields.cell_fields()])
def test_a_read_only_view_reaches_no_writable_memory(field):
    """PR 2 delta D2, plant P1: ``grid.material.base.obj[0, 0, 0] = 0`` wrote the world through the old memoryview
    view. A reader's view is a frozen copy now, whose chain ends in immutable bytes. Proven by restoring the
    memoryview view: every row finds a writable base."""
    g = _grid()
    seen: list[list[object]] = []
    reader = ("damage.thermal", ("integrity",)) if field == "temperature" else ("heat", ("temperature",))
    plant = _Plant(lambda grid: seen.append(_writable_bases(grid.field(field))), name=reader[0], reads=(field,),
                   writes=reader[1])  # fmt: skip
    with g.writing(writer=None):
        physics._run_as(g, plant, 1.0, LawInputs())  # a law that doesn't write ``field`` reads it
        seen.append(_writable_bases(g.field(field)))  # the orchestrator's own window reads too
    assert seen == [[], []]


def test_a_read_only_view_follows_every_change_to_its_field():
    """The read-only copies are cached per field, so each change must drop its field's copy: a writer's block
    (revocation), and Topology's paint and destroy. Proven by deleting each ``_views.pop``: its read goes stale."""
    g = _grid()
    one = np.zeros(g.shape, dtype=bool)
    one[0, 0, 0] = True
    seen: list[float] = []
    with g.writing(writer=None):
        seen += [float(g.temperature[0, 0, 0]), float(g.material[0, 0, 0])]  # cache both
        physics._run_as(g, _Plant(lambda grid: _set(grid.temperature, 30.0)), 1.0, LawInputs())
        seen.append(float(g.temperature[0, 0, 0]))
        destroy(g, one)
        seen.append(float(g.material[0, 0, 0]))
        paint(g, one, "wood")
        seen.append(float(g.material[0, 0, 0]))
    assert seen == [20.0, MATERIALS["concrete"].id, 30.0, AIR_ID, MATERIALS["wood"].id]


@pytest.mark.parametrize("law", physics.DEFAULT_LAWS, ids=lambda law: law.name)
def test_every_shipped_law_answers_the_whole_protocol(law):
    # The orchestrator prepares only per-substep laws, so a per-record law's prepare is reached only here; each law
    # still answers every member (sim_core.md §5), so a cadence change can't meet a missing one.
    g = _grid()
    state = law.new_state(g)
    with g.writing(writer=None):
        inputs = law.prepare(g, state, Exposure((), 1))
        bound = law.stable_dt(g, state)
    assert set(law.bound_reads) <= set(law.reads)
    assert bound > 0
    assert inputs.loads == ()
    assert (inputs.power_w is None) or law.name == "heat"


def test_the_region_tables_version_is_topology_s():
    # field_version("regions") moves exactly when a Topology batch changes the table (sim_core.md §7).
    g = _grid()
    before = g.field_version("regions")
    with constructing(g):
        paint(g, g.solid, "air")
    assert g.field_version("regions") == (0, g.topology_version)
    assert g.topology_version > before[1]


def test_a_field_written_in_construction_s_window_moves_its_version():
    # PR 4a review, Determinism N-1: a field handed out writable outside a narrowed block (construction's window)
    # changed its values without moving its version, so a cache keyed on it could serve the old values.
    g = _grid()
    before = g.field_version("temperature")
    with constructing(g):
        g.temperature[...] = 999.0
    assert g.field_version("temperature") != before
    untouched = g.field_version("integrity")
    with constructing(g):
        pass
    assert g.field_version("integrity") == untouched


def test_no_version_a_rolled_back_window_reached_is_reached_again():
    # PR 4a review, Architecture S2: eviction is the type's, not one owner's. A window that rolls back restores the
    # counts, so a different later edit could reach the same count; the grid's rollbacks are part of every key and
    # never go back.
    g = _grid()
    seen = []

    def paint_then_undo():
        with constructing(g):
            paint(g, g.solid, "air")
            seen.append(g.field_version("material"))
            raise RuntimeError("undo")

    with pytest.raises(RuntimeError, match="undo"):
        paint_then_undo()
    (inside,) = seen
    with constructing(g):
        paint(g, g.solid, "air")
    assert g.field_version("material")[1] == inside[1]  # the same count, reached by a later edit
    assert g.field_version("material") != inside


def test_a_law_named_like_a_registered_one_gets_no_token():
    """PR 2 delta SF-1 and D1, plant P2: an object named "damage.thermal" that isn't the registered law writes nothing
    through ``run_law``, so a small adapter can't impersonate a law. Proven by restoring the name lookup: it writes."""
    g = _grid()
    impostor = _Plant(
        lambda grid: _set(grid.integrity, 0.5), name="damage.thermal", reads=("integrity",), writes=("integrity",)
    )
    with g.writing(writer=None), pytest.raises(ValueError, match="read-only"):
        physics.run_law(g, impostor, 1.0, LawInputs(), state=STATELESS)
    assert g.integrity[0, 0, 0] == 1.0


def test_a_law_must_declare_what_it_reads():
    g = _grid()
    with g.writing(writer=None), pytest.raises(ValueError, match="declares no reads"):
        physics.run_law(g, _Plant(lambda grid: None, reads=None), 1.0, LawInputs(), state=STATELESS)  # type: ignore[arg-type]


def test_the_orchestrators_window_writes_nothing_itself():
    g = _grid()
    with g.writing(writer=None), pytest.raises(ValueError, match="read-only"):
        _set(g.temperature, 40.0)
    with g.writing(writer=None), pytest.raises(UndeclaredWriter, match="only Topology applies it"):
        g.name_region("x", np.ones(g.shape, dtype=bool), footprint_of([CUBE]), solid=True)
    assert g.temperature[0, 0, 0] == 20.0


def test_only_each_writers_owner_holds_its_token():
    """The architecture plant: code outside construction writing as construction inside the world's window. A name
    is no longer a writer, a token can't be made or claimed from here, and construction's own token never narrows."""
    g = _grid()
    for name in ("construction", "topology", "heat"):  # each owner claimed its token at import: a writer has one holder
        with pytest.raises(UndeclaredWriter, match="granted already"):
            claim(name)
    with pytest.raises(UndeclaredWriter, match="not a writer the field registry knows"):
        claim("pyrolysis")
    with pytest.raises(UndeclaredWriter, match=r"granted by writers\.claim"):
        WriterToken("construction", object())
    with g.writing(writer=None), pytest.raises(UndeclaredWriter, match="not a writer's token"), g.as_writer("heat"):  # type: ignore[arg-type]
        pass  # pragma: no cover - refused before the block runs
    with g.writing(writer=None), pytest.raises(UndeclaredWriter, match="never narrows"):
        g.as_writer(scene._CONSTRUCTION).__enter__()
    with pytest.raises(UndeclaredWriter, match="not a writer's token"), g.writing(writer="construction"):  # type: ignore[arg-type]
        pass  # pragma: no cover - refused before the window opens
    with pytest.raises(UndeclaredWriter, match="opened by construction or by an orchestrator"):
        g.writing(writer=topology._TOPOLOGY).__enter__()
    with pytest.raises(WindowClosed, match="only inside the write window"):
        g.as_writer(topology._TOPOLOGY).__enter__()
    assert not g.is_writing


def test_a_paint_needs_every_field_it_writes_declared_for_topology(monkeypatch):
    """Arch N2: paint narrows region masks too, so it checks the regions writer, not only material's."""
    from simcore.core import writers  # noqa: PLC0415 - the registry lookup the gate reads

    real = writers.writers_of  # type: ignore[attr-defined]  # the gate's own import, patched below
    monkeypatch.setattr(writers, "writers_of", lambda f: () if f == "regions" else real(f))
    g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    with pytest.raises(UndeclaredWriter, match="'topology' is not a declared writer of 'regions'"), constructing(g):
        paint(g, np.ones(g.shape, dtype=bool), "wood")
    assert repr(topology._TOPOLOGY) == "WriterToken('topology')"


def test_construction_is_over_once_anything_has_run():
    g = _grid()
    with g.writing(writer=None):
        pass
    with pytest.raises(UndeclaredWriter, match="never after"), constructing(g):
        pass  # pragma: no cover - refused before the window opens
    assert not g.is_writing


# -- Topology -------------------------------------------------------------------------------------------------


def test_topology_bumps_the_version_once_per_batch_that_changes_something():
    g = _grid()
    v = g.topology_version
    everything = np.ones(g.shape, dtype=bool)
    half = np.zeros(g.shape, dtype=bool)
    half[: g.shape[0] // 2] = True
    with g.writing(writer=None):
        assert topology.apply(g, [topology.Destroy(half), topology.Destroy(everything)]) == everything.sum()
        assert g.topology_version == v + 1  # two requests, one batch
        assert topology.apply(g, [topology.Destroy(everything)]) == 0  # all air now: nothing changes
        assert topology.apply(g, []) == 0
        assert g.topology_version == v + 1
        topology.apply(g, [topology.Paint(half, "wood")])
    assert g.topology_version == v + 2
    assert (g.material[half] != AIR_ID).all()
    assert (g.material[~half] == AIR_ID).all()


def test_a_batch_moves_the_version_only_if_it_changes_a_value():
    """PR 2 delta SF-2: one definition of a changing batch, a changed cell value or region table, for paint as for
    destroy. Proven by making paint set ``_edited`` unconditionally again: the empty and same-material rows bump."""
    g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    left = np.zeros(g.shape, dtype=bool)
    left[: g.shape[0] // 2] = True
    with constructing(g):
        paint(g, left, "concrete", "slab", footprint=footprint_of([CUBE]))
    versions = [g.topology_version]
    with g.writing(writer=None):
        for request in (
            topology.Paint(np.zeros(g.shape, dtype=bool), "wood"),  # empty: no change
            topology.Paint(~left, "air"),  # air over air at integrity 0: no change
            topology.Paint(left, "concrete"),  # the same material, but it takes the cells from "slab": a change
            topology.Paint(left, "concrete"),  # now nothing at all changes
            topology.NameRegion("void", np.zeros(g.shape, dtype=bool), footprint_of([CUBE]), False),  # a new name
        ):
            topology.apply(g, [request])
            versions.append(g.topology_version)
    assert versions == [1, 1, 1, 2, 2, 3]


def test_a_strike_that_breaks_nothing_leaves_the_version_where_it_was():
    """Wire S1's zero-change case, on the strike path: the version counts batches that changed the world."""
    g = _grid()
    with g.writing(writer=None):
        effect = physics.strike(g, (0.5, 0.5, 0.5), 1.0, 0.2)
    assert effect.destroyed_cells == 0
    assert g.integrity.min() < 1.0  # it landed, and broke nothing
    assert g.topology_version == 1  # _grid's construction batch only


def test_a_window_that_rolls_back_restores_the_topology_version():
    g = _grid()
    v = g.topology_version
    seen: list[int] = []

    def destroy_then_fail() -> None:
        with g.writing(writer=None):
            topology.apply(g, [topology.Destroy(np.ones(g.shape, dtype=bool))])
            seen.append(g.topology_version)
            raise RuntimeError("midway")

    with pytest.raises(RuntimeError, match="midway"):
        destroy_then_fail()
    assert seen == [v + 1]
    assert g.topology_version == v
    assert g.solid.all()


def test_a_batch_that_raises_after_an_edit_counts_it_and_leaks_nothing_into_the_next():
    """Exec NIT 3, Wire N3: a batch caught inside a still-open window changed the cells, so it counts once, and the
    next batch, which changes nothing, doesn't bump for it."""
    g = _grid()
    v = g.topology_version

    def paint_then_refuse():
        yield topology.Paint(np.ones(g.shape, dtype=bool), "wood")
        raise ValueError("refused midway")

    with g.writing(writer=None):
        with pytest.raises(ValueError, match="refused midway"):
            topology.apply(g, paint_then_refuse())
        assert g.topology_version == v + 1
        topology.apply(g, [])
        assert g.topology_version == v + 1


def test_construction_goes_through_topology_one_batch_per_apply():
    g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    assert g.topology_version == 0
    with constructing(g):
        topology.apply(g, [topology.Paint(np.ones(g.shape, dtype=bool), m) for m in ("wood", "steel")])
        with pytest.raises(UndeclaredWriter, match="only Topology applies it"):
            g.paint(np.ones(g.shape, dtype=bool), "wood")  # painted straight in the window: refused
        g.temperature[:] = 50.0  # construction's own field, not a world edit
        with pytest.raises(ValueError, match="read-only"):
            _set(g.material, 0)  # Topology's field: even construction changes it only through Topology
    assert g.topology_version == 1
    assert (g.material == MATERIALS["steel"].id).all()
    assert SCENE.build(MATERIALS, dx_m=0.2).topology_version == 1  # Scene.build's one batch of requests


def test_overlapping_paints_apply_in_emission_order():
    """Wire S2: a request's key is its place in the batch, and that order is load-bearing where paints overlap."""
    cells = []
    for order in (("wood", "steel"), ("steel", "wood")):
        g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
        with constructing(g):
            topology.apply(g, [topology.Paint(np.ones(g.shape, dtype=bool), m) for m in order])
        cells.append(g.material.copy())
    assert (cells[0] == MATERIALS["steel"].id).all()
    assert (cells[1] == MATERIALS["wood"].id).all()


def test_a_per_record_law_whose_effects_disagree_with_topology_is_refused():
    """Arch N1: an effect's destroyed count is what Topology destroyed, one fact; a law that misreports it raises."""

    @dataclass(frozen=True)
    class _Liar:
        name: str = "damage.loads"
        version: int = 1
        cadence: Cadence = Cadence.PER_RECORD
        reads: tuple[str, ...] = ("material",)
        writes: tuple[str, ...] = ("integrity",)
        bound_reads: tuple[str, ...] = ()
        store_reads: tuple[str, ...] = ()

        def new_state(self, grid: MaterialGrid) -> LawState:
            return STATELESS

        def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
            return LawInputs()

        def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
            return math.inf

        def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
            return Changes((topology.Destroy(np.ones(grid.shape, dtype=bool)),), (LoadEffect(0, 0.0, 0.0),))

    g = _grid()
    with g.writing(writer=None), pytest.raises(RuntimeError, match="reported 0 destroyed cells"):
        physics.Physics(g, (_Liar(),)).resolve_loads(())


# -- damage's laws ----------------------------------------------------------------------------------------------


def test_two_loads_in_one_record_count_each_broken_cell_once():
    """Every load of a record resolves before Topology applies the batch, so a cell two loads break is counted by the
    first, and the record's destroyed volume is the volume that really went."""
    g = _grid()
    load = Load("strike", (0.5, 0.5, 0.5), 5.0e7, 0.2)
    with g.writing(writer=None):
        first, second = physics.Physics(g).resolve_loads((load, load))
    destroyed = int((~g.solid).sum())
    assert first.destroyed_cells > 0
    assert first.destroyed_cells + second.destroyed_cells == destroyed
    assert first.absorbed_j == second.absorbed_j  # both landed on the same solid cells: none was gone yet


def test_damage_resolves_no_load_kind_it_does_not_know():
    g = _grid()
    with g.writing(writer=None), pytest.raises(ValueError, match="no 'bullet' load"):
        physics.Physics(g).resolve_loads((Load("bullet", (0.5, 0.5, 0.5), 1.0, 0.2),))
    assert g.integrity.min() == 1.0


def test_thermal_damage_asks_for_no_destruction_when_nothing_breaks():
    g = _grid()
    with constructing(g):
        g.temperature[:] = 2000.0  # far past concrete's limit, for one short step
    with g.writing(writer=None):
        assert physics.run_law(g, damage.THERMAL, 1e-3, LawInputs(), state=STATELESS) == (Changes(), 0)
    assert g.integrity.max() < 1.0


# -- the caches (sim_core.md §5, §7): the bound per bound_reads' versions, heat's face conductances per material ------


@dataclass(frozen=True)
class _Bounded:
    """A per-substep law that writes nothing and counts its ``stable_dt`` evaluations, its bound reading ``reads``."""

    name: str
    reads: tuple[str, ...]
    calls: list[int] = field(default_factory=list)
    version: int = 1
    cadence: Cadence = Cadence.PER_SUBSTEP
    writes: tuple[str, ...] = ()

    @property
    def bound_reads(self) -> tuple[str, ...]:
        return self.reads

    @property
    def store_reads(self) -> tuple[str, ...]:
        return ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        return LawInputs()

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        self.calls.append(1)
        return math.inf

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        return Changes()


def test_a_bound_is_re_evaluated_when_a_field_it_reads_changes_and_not_otherwise():
    """sim_core.md §7 (Perf S3, DA-S9): a law's bound is cached on its bound_reads' versions. Heat changes temperature
    every substep, so a bound reading temperature is evaluated each step; one reading material only once. Proven by
    making ``Physics._law_bound`` ignore the version key: the temperature row stays at 1."""
    g = _grid()
    with constructing(g):
        g.temperature[0, 0, 0] = 500.0  # a gradient, so heating really changes temperature
    hot, cold = _Bounded("test.hot", ("temperature",)), _Bounded("test.cold", ("material",))
    orchestrator = physics.Physics(g, (heat.HEAT, hot, cold))
    with g.writing(writer=None):
        for _ in range(3):
            orchestrator.run(0.5, refine=1, exposure=NO_SOURCES)
    assert (len(hot.calls), len(cold.calls)) == (3, 1)


@dataclass(frozen=True)
class _Peeks(_Bounded):
    """A law whose bound declares ``material`` but reads ``temperature``, or whose prepare reads it."""

    where: str = "bound"

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        if self.where == "prepare":
            _ = grid.temperature
        return LawInputs()

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        if self.where == "bound":
            _ = grid.temperature
        return math.inf


@pytest.mark.parametrize("where", ["bound", "prepare"])
def test_a_bound_or_a_prepare_reading_an_undeclared_field_raises(where):
    # PR 4a review, Architecture S1: the bound is cached on its bound_reads' versions, so a bound that read more
    # would be served stale for ever; prepare's reads are the law's too. Both run narrowed to what they declare, at
    # rest (construction's warm-up) and in a window. Proven by running them unnarrowed: neither raises.
    g = _grid()
    law = _Peeks("test.peeks", ("material",), where=where)

    def build_then_run():
        orchestrator = physics.Physics(g, (law,))
        orchestrator.warm(())
        with g.writing(writer=None):
            orchestrator.run(0.5, refine=1, exposure=NO_SOURCES)

    with pytest.raises(UndeclaredRead, match="temperature"):
        build_then_run()


class _PeekingState:
    """A law state whose warm-up reads temperature, which its law doesn't declare."""

    def builds(self):
        return {}

    def warm(self, grid, sources):
        _ = grid.temperature


@dataclass(frozen=True)
class _PeeksInWarm(_Bounded):
    def new_state(self, grid: MaterialGrid) -> LawState:
        return _PeekingState()


def test_a_law_state_warming_up_reads_only_what_its_law_declares():
    # PR 4a delta, NIT: Physics.warm runs each law state's warm-up narrowed to the law's reads, at rest. Proven by
    # warming unnarrowed: the read of temperature goes through.
    g = _grid()
    orchestrator = physics.Physics(g, (_PeeksInWarm("test.warm", ("material",)),))
    with pytest.raises(UndeclaredRead, match="temperature"):
        orchestrator.warm(())


def test_a_bare_orchestrator_on_a_rolled_back_grid_serves_no_stale_cache():
    # PR 4a review, Executor S1 and Architecture S2: heat's face conductances and the bound, cached on material's
    # version, built inside a window that rolls back, must not serve a different later edit that reaches the same
    # count. Any owner, not only Simulation: the rollbacks are part of the key. Proven by not counting rollbacks.
    g = _grid()
    orchestrator = physics.Physics(g, (heat.HEAT,))
    with g.writing(writer=None):
        orchestrator.run(0.5, refine=1, exposure=NO_SOURCES)

    def edit_and_run(cells, then_raise):
        with g.writing(writer=None):
            destroy(g, cells)
            orchestrator.run(0.5, refine=1, exposure=NO_SOURCES)
            if then_raise:
                raise RuntimeError("undo")

    first, second = np.zeros(g.shape, bool), np.zeros(g.shape, bool)
    first[g.solid.nonzero()[0][0], g.solid.nonzero()[1][0], g.solid.nonzero()[2][0]] = True
    second[g.solid.nonzero()[0][-1], g.solid.nonzero()[1][-1], g.solid.nonzero()[2][-1]] = True
    with pytest.raises(RuntimeError, match="undo"):
        edit_and_run(first, then_raise=True)
    edit_and_run(second, then_raise=False)
    fresh = heat.face_conductances(g)
    state = orchestrator._states["heat"]
    assert isinstance(state, heat.HeatState)
    cached = state.faces(g)
    assert all(np.array_equal(a, b) for (_, a), (_, b) in zip(cached, fresh, strict=True))


class _DestroyOnce:
    """A per-substep law that asks Topology to destroy ``mask`` on its first substep: a mid-step topology change."""

    name, version, cadence = "test.destroy_once", 1, Cadence.PER_SUBSTEP
    reads, writes, bound_reads, store_reads = ("material",), (), (), ()

    def __init__(self, mask: np.ndarray) -> None:
        self.mask, self.steps = mask, 0

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        return LawInputs()

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        self.steps += 1
        return Changes((topology.Destroy(self.mask),)) if self.steps == 1 else Changes()


def _cached_or_not(monkeypatch: pytest.MonkeyPatch, *, cached: bool) -> bytes:
    """Heat on a wood-and-steel grid under a fire, a block of steel destroyed after the first of eight substeps."""
    monkeypatch.setattr(fields, "REQUESTS", {**fields.REQUESTS, "test.destroy_once": ("destroy",)})  # declared (O195)
    if not cached:  # the uncached module functions: conductances and the bound recomputed on every call
        monkeypatch.setattr(heat.HeatState, "faces", lambda self, grid: heat.face_conductances(grid))
        monkeypatch.setattr(
            physics.Physics, "_law_bound", lambda self, law: law.stable_dt(self._grid, self._states[law.name])
        )
    g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    steel = np.zeros(g.shape, dtype=bool)
    steel[2:4, 2:4, :2] = True
    with constructing(g):
        paint(g, np.ones(g.shape, dtype=bool), "wood")
        paint(g, steel, "steel")
        g.temperature[:] = np.random.default_rng(3).uniform(20, 200, g.shape)
    fire = Exposure(standing({"fire": HeatSource((0.5, 0.5, 0.3), 0.3, 5e4)}, 1), 1)
    with g.writing(writer=None):
        taken = physics.Physics(g, (heat.HEAT, _DestroyOnce(steel))).run(2.0, refine=8, exposure=fire)
    assert taken == 8  # wood's and steel's bounds are past 2 s at 0.2 m: refine alone sets the count
    assert not g.solid[steel].any()  # the destruction landed, so the cached conductances had to rebuild
    return g.temperature.tobytes()


def test_a_law_requesting_a_world_edit_the_registry_doesnt_list_is_refused():
    """O195: Topology writes on a law's behalf only for the kinds `fields.REQUESTS` lists. Plant: drop the check in
    `physics._declared`, and the destroy lands (red)."""
    g = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    with constructing(g):
        paint(g, np.ones(g.shape, dtype=bool), "steel")
    law = _DestroyOnce(np.ones(g.shape, dtype=bool))
    with g.writing(writer=None), pytest.raises(UndeclaredWriter, match="doesn't list"):
        physics.run_law(g, law, 0.1, LawInputs(), state=STATELESS)
    assert g.solid.all()  # refused before Topology applied anything


def test_heats_cached_conductances_and_bound_give_the_uncached_bits(monkeypatch):
    """sim_core.md §11 bar 5's reference path: the cached face conductances and stable_dt give exactly the bits the
    uncached module functions give, across a topology change mid-step. Proven by making ``HeatState.faces`` never
    rebuild (keep the first build whatever the version): the bits differ after the destruction."""
    cached = _cached_or_not(monkeypatch, cached=True)
    assert cached == _cached_or_not(monkeypatch, cached=False)


# -- store reads (O269): a store law declares the body_points rows it reads, and is held to them -----------------------


_PROBE_FIELDS = tuple(
    fields.FieldSpec(name, "float64", "J", physics.POINTS, saved=True, digested=True, writers=(writer,))
    for name, writer in (("t.own", "t.law"), ("t.other", "t.elsewhere"))
)


@dataclass(frozen=True)
class _StoreLaw:
    """A per-tick store law that reads ``read`` from the window and ``held_read`` as held, declaring ``store_reads``."""

    store_reads: tuple[str, ...]
    read: str | None = None
    held_read: str | None = None
    name: str = "t.law"
    version: int = 1
    cadence: Cadence = Cadence.PER_TICK
    reads: tuple[str, ...] = ()
    writes: tuple[str, ...] = ("t.own",)
    bound_reads: tuple[str, ...] = ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        raise AssertionError("a per-tick law is given no prepared inputs")

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        assert inputs.store is not None
        assert inputs.held is not None
        if self.read is not None:
            inputs.store.read(self.read, 1)
        if self.held_read is not None:
            inputs.held.read(self.held_read, 1)
        inputs.store.writable("t.own", 1)[:] = 1.0
        return Changes()


def _probe_store() -> PointsDraft:
    rows = {f.name: {1: np.zeros(2)} for f in _PROBE_FIELDS}
    bodies = BodiesDraft({1: cast(Any, SimpleNamespace(archetype=1))}, 1)
    return Points(rows).draft({f.name: f.writers for f in _PROBE_FIELDS}, bodies=bodies)


def _tick(law: _StoreLaw) -> PointsDraft:
    store = _probe_store()
    orchestrator = physics.Physics(_grid(), (law,), fields=(*fields.FIELDS, *_PROBE_FIELDS))
    orchestrator.run_tick(1.0, cells=False, tick=1, store=store, held=store.found())
    return store


@pytest.mark.parametrize(
    ("law", "match"),
    [
        (_StoreLaw(store_reads=("t.own",), read="t.other"), "t.law read 't.other', which its store_reads"),
        (_StoreLaw(store_reads=("t.own",), held_read="t.other"), "t.law read 't.other' as held"),
    ],
    ids=["window", "held"],
)
def test_a_store_law_reads_only_the_rows_its_store_reads_declare(law, match):
    """O269 (A2): a store law's reads of the store are declared, from the window and as held, so its lanes' keys see
    them. Proven by deleting each check (`PointsDraft._check_read` in `read`, and the orchestrator's `HeldFor`):
    each row goes green without its check."""
    with pytest.raises(UndeclaredRead, match=match):
        _tick(law)


def test_a_narrowed_store_hands_out_a_row_to_write_only_if_it_is_declared_read():
    """O269: `writable` hands out the row as it stands, so it is a read too. `check_laws` already refuses a store law
    whose store reads leave out a row it writes, so this holds the store's own check, the line behind it. Plant:
    delete `_check_read` in `PointsDraft.writable` (red)."""
    store = _probe_store()
    with store.narrow(physics._STORE_TOKEN, "t.law", reads=()), pytest.raises(UndeclaredRead, match=r"'t\.own'"):
        store.writable("t.own", 1)


def test_a_narrowed_store_hands_no_law_its_rows_whole():
    """Delta review, EX-6: a narrowed law reads only through `read`, so the draft keeps its rows private and refuses
    `found` while narrowed; outside a narrowing the window's owner takes them whole. Plant: drop the refusal (red)."""
    store = _probe_store()
    assert not hasattr(store, "rows")
    with (
        store.narrow(physics._STORE_TOKEN, "t.law", reads=("t.own",)),
        pytest.raises(UndeclaredRead, match=r"read\(\)"),
    ):
        store.found()
    assert set(store.found().rows) >= {"t.own", "t.other"}


@dataclass(frozen=True)
class _BlindLaw:
    """A per-tick law that writes no body field and records which store it is handed."""

    seen: list[tuple[object, object]]
    name: str = "t.blind"
    version: int = 1
    cadence: Cadence = Cadence.PER_TICK
    reads: tuple[str, ...] = ("material",)
    writes: tuple[str, ...] = ()
    bound_reads: tuple[str, ...] = ()
    store_reads: tuple[str, ...] = ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        raise AssertionError("a per-tick law is given no prepared inputs")

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        self.seen.append((inputs.store, inputs.held))
        return Changes()


@pytest.mark.parametrize("cells", [True, False], ids=["a-cell-window", "no-cell-window"])
def test_a_law_that_writes_no_body_field_is_handed_no_store(cells):
    """O269 (review round 1, ARCH-1, TB-2, EX-1): a law that writes no ``body_points`` field declares no store
    reads, so it is handed neither the store's window nor the held store, and can't read a row its lanes' keys
    don't see. Plant: hand it ``inputs`` as the store laws are (red, both ways)."""
    law = _BlindLaw(seen=[])
    store = _probe_store()
    grid = _grid()
    orchestrator = physics.Physics(grid, (law,), fields=(*fields.FIELDS, *_PROBE_FIELDS))
    with constructing(grid) if cells else contextlib.nullcontext():
        orchestrator.run_tick(1.0, cells=cells, tick=1, store=store, held=store.found())
    assert law.seen == [(None, None)]


class _FalsyHeld:
    """A held store that is falsy, as an empty mapping-like reader may be: it is still a store, and still gated."""

    def __init__(self, found: object) -> None:
        self.found = found

    def __bool__(self) -> bool:
        return False

    def __getattr__(self, name: str) -> object:
        return getattr(self.found, name)


def test_a_falsy_held_store_is_still_handed_through_the_laws_view():
    """Delta review, TB-8: the held store is wrapped whenever there is one, tested by ``is None``, not truthiness, so
    a falsy reader can't reach a law unwrapped and let it read a row its store reads don't declare. Plant: wrap it as
    ``held and HeldFor(...)`` (red)."""
    law = _StoreLaw(store_reads=("t.own",), held_read="t.other")
    store = _probe_store()
    orchestrator = physics.Physics(_grid(), (law,), fields=(*fields.FIELDS, *_PROBE_FIELDS))
    with pytest.raises(UndeclaredRead, match=r"'t\.other' as held"):
        orchestrator.run_tick(1.0, cells=False, tick=1, store=store, held=cast(Any, _FalsyHeld(store.found())))


def test_a_store_law_reads_what_it_declares_and_the_store_is_open_to_reads_outside_a_narrowing():
    store = _tick(_StoreLaw(store_reads=("t.other", "t.own"), read="t.other", held_read="t.other"))
    assert store.read("t.own", 1).tolist() == [1.0, 1.0]  # not narrowed: the window's own reader reads any row


@pytest.mark.parametrize(
    "law",
    [
        _StoreLaw(store_reads=("material",)),  # a cell field
        replace(_StoreLaw(store_reads=("t.own",)), name="t.reader", writes=()),  # by a law that writes no row
        _StoreLaw(store_reads=()),  # a store law leaving out the row it writes: it would raise on the first actor
    ],
    ids=["a-cell-field", "a-law-writing-no-row", "a-store-law-not-reading-its-own-row"],
)
def test_the_tuple_refuses_store_reads_beyond_body_points_or_by_a_law_that_writes_none(law):
    """O269: store reads name body_points fields, only a law that writes some declares any, and a store law declares
    the rows it writes, since `writable` reads them (review round 1, EX-2). Plant: delete each check in
    `physics._check_store_reads` (its row red)."""
    with pytest.raises(ValueError, match=r"store reads .* (only a store law|leave them out)"):
        physics.check_laws((law,), (*fields.FIELDS, *_PROBE_FIELDS))


def test_a_lane_is_keyed_on_a_law_upstream_only_through_store_reads():
    """O269 (A2): a row reading a need's field is downstream of every law whose output that need reads from the
    store, though no cell field joins them: before, a store law's ``reads`` were empty and the closure stopped at it.
    Plant: drop ``store_reads`` from `lanes.lane_key`'s closure (red)."""
    from simcore.core.stimuli.lanes import lane_key  # noqa: PLC0415 - the lanes are another module's subject

    need = _StoreLaw(store_reads=("t.other", "t.own"))
    feeder = replace(_StoreLaw(store_reads=("t.other",)), name="t.elsewhere", writes=("t.other",))
    row = SimpleNamespace(name="r", derivation_version=1, reads=("t.own",))
    assert lane_key(row, (need, feeder)).producers == (("t.elsewhere", 1), ("t.law", 1))


def test_a_law_s_held_view_answers_as_the_store_it_wraps_but_for_undeclared_reads():
    """O269: `HeldFor` narrows only reads; who is there, which rows a joiner has and each body's archetype are the
    held store's own answers."""
    from simcore.core.law import HeldFor  # noqa: PLC0415 - the orchestrator builds it; this test holds its passthrough

    found = _probe_store().found()
    view = HeldFor(found, "t.law", frozenset({"t.own"}))
    assert view.actors() == found.actors() == (1,)
    assert view.has("t.other", 1)
    assert not view.has("t.other", 2)
    assert view.archetype(1) == found.archetype(1) == 1
    assert view.read("t.own", 1).tolist() == [0.0, 0.0]
