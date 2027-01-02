"""The per-tick digest (sim_core.md §9): its byte form, golden bytes for one tick, what moves it, what it reuses, and
the registry as its source (§6). A replay from a loaded state hashing the live run's bytes is
`tests/test_checkpoint.py`'s.
"""

from __future__ import annotations

import dataclasses
import hashlib
import struct
from collections.abc import Mapping

import numpy as np
import pytest

from simcore.core import fields, imagination, topology
from simcore.core.exposure import SourceExposure
from simcore.core.fields import CONSTRUCTION, LOADER, FieldSpec
from simcore.core.fuel import FuelSnapshot, FuelStore
from simcore.core.grid import MaterialGrid
from simcore.core.intents import Ignite, Strike
from simcore.core.refusals import RefusalCode
from simcore.core.regions import RegionEntry
from simcore.core.simulation import T3, Simulation
from simcore.core.tick_digest import (
    FUEL_STORE,
    REFUSAL_NUMBER,
    SCHEME,
    Member,
    MemberDigests,
    StateDigest,
    array_member,
    combine,
    fuel_members,
    record_member,
)
from simcore.core.world import HeatSource, World
from simcore.protocol.encoding import snapshot
from tests._fuel import COMPONENTS, SIX_STICKS, empty_store, fuelled_documents
from tests._sim import imagine, no_fuel, no_needs, record, world_of
from tests.test_determinism import FIRE_W, LIMITS, MATERIALS, SCENE

IGNITE = Ignite(power_w=FIRE_W, radius_m=0.3)


def _sim(
    dx_m: float = 0.2, sources: Mapping[str, HeatSource] | None = None, fuel: FuelStore | None = None
) -> Simulation:
    world = World(SCENE.build(MATERIALS, dx_m=dx_m), limits=LIMITS, sources=sources, fuel=fuel or no_fuel())
    return Simulation(world, config=T3, needs=no_needs(T3))


def _members(sim: Simulation) -> dict[str, Member]:
    return {m.name: m for m in sim.checkpoint().members}


# -- the byte form, written out here independently of the module's helpers ---------------------------------------------


def _u64(n: int) -> bytes:
    return n.to_bytes(8, "little")


def _s(text: str) -> bytes:
    return _u64(len(text.encode())) + text.encode()


def test_an_array_member_hashes_its_c_order_little_endian_bytes():
    values = np.arange(6, dtype=">f8").reshape(2, 3)  # big-endian in memory: the member is little-endian bytes
    hashed = array_member("t", values.T)  # a Fortran-ordered view: the member is C-order bytes of what it shows
    expected = b"".join(struct.pack("<d", v) for v in values.T.ravel(order="C"))
    assert hashed.member == Member("t", "<f8", (3, 2), hashlib.sha256(expected).digest())
    assert hashed.nbytes == len(expected) == 48


def test_a_record_member_writes_each_row_in_order_with_exact_types():
    hashed = record_member("r", [("fire", 3, 0.5), ("é", 0, -1.0)])
    expected = _s("fire") + _u64(3) + struct.pack("<d", 0.5) + _s("é") + _u64(0) + struct.pack("<d", -1.0)
    assert hashed.member == Member("r", "rec", (2,), hashlib.sha256(expected).digest())
    for bad in (True, np.float64(1.0), np.int64(1), None):  # a bool is no int here, a numpy scalar neither
        with pytest.raises(TypeError, match="no form"):
            record_member("r", [(bad,)])


def test_the_tick_digest_combines_scheme_tick_topology_and_each_members_identity_in_order():
    a = Member("material", "|u1", (2, 3, 4), bytes(range(32)))
    b = Member("records", "rec", (0,), bytes(32))
    data = _s(SCHEME) + _u64(7) + _u64(2)
    data += _s("material") + _s("|u1") + _u64(3) + _u64(2) + _u64(3) + _u64(4) + bytes(range(32))
    data += _s("records") + _s("rec") + _u64(1) + _u64(0) + bytes(32)
    hashed = combine(7, 2, [a, b])
    assert hashed.member.digest == hashlib.sha256(data).digest()
    assert hashed.nbytes == len(data)
    assert combine(7, 2, [b, a]).member.digest != hashed.member.digest  # order is part of it


def test_refusal_numbers_follow_the_append_only_enum_from_one():
    assert list(REFUSAL_NUMBER.values()) == list(range(1, len(RefusalCode) + 1))
    assert REFUSAL_NUMBER[next(iter(RefusalCode))] == 1  # 0 is kept for no refusal


# -- golden bytes for one tick -----------------------------------------------------------------------------------------

# The determinism scene at 0.2 m, its crate lit at tick 1 (not a physics tick, so every value is construction's or the
# record's: no float the laws compute). Recorded at step 6a (re-recorded in its round-1 fold, when member 4 gained each
# region's solid flag; at 5b PR 2 for `sha256/raw-2`: a record row's actor and reason, and members 6, 7 and 9; and for
# `sha256/raw-3`, member 4's debris pool and air fill, O251; at 5b PR (3b), member 8's `tissue.skin`, a body law's
# field, registered in every world, then member 8 as `<f8` arrays, O275; at 6.0b for `sha256/raw-4`, member 10, the fuel
# store, empty here, O219, and member 5's trailer, whether the tick ran, O282); a change is a digest break (sim_core.md
# §12).
GOLDEN_TICK_1 = "6563fe51b8d64f7fbfbf367574282af14a6cc2febd4bfb78dd46d7d0fd84f60e"
# Review Wr1: member 10 holding fuel, pinned. The six sticks at 0.2 m from their documents, tick 1 (no physics).
GOLDEN_FUELLED_TICK_1 = "988a10f1ac84a86b37823b44a944f66c53339bee99d3b8b40ae55a2cc0d68a38"


def test_the_digest_of_one_tick_is_its_golden_bytes():
    sim = _sim()
    report = sim.step([record(IGNITE, "crate", tick=1)])
    assert report.digest.hex() == GOLDEN_TICK_1


def test_the_digest_of_one_tick_of_a_world_with_fuel_is_its_golden_bytes():
    sim = Simulation.from_documents(fuelled_documents(SIX_STICKS), dx_m=0.2, config=T3, needs=no_needs(T3))
    assert sim.step(()).digest.hex() == GOLDEN_FUELLED_TICK_1


# -- what moves it -----------------------------------------------------------------------------------------------------


def test_a_zero_power_source_alone_moves_the_digest():
    lit, unlit = _sim(), _sim()
    a = lit.step([record(Ignite(power_w=0.0, radius_m=0.3), "crate", tick=1)])
    b = unlit.step(())
    assert a.digest != b.digest  # holds through the records member alone (one run has a record); the guard is next
    assert _members(lit)["sources"] != _members(unlit)["sources"]  # the source itself, not only its record


def test_a_refusal_alone_moves_the_digest():
    # Two refused strikes that change nothing: only their refusal codes differ, so only the records member can.
    off, missing = _sim(), _sim()
    a = off.step([record(Strike(energy_j=1.0, sigma_m=0.2, point_m=(2.9, 2.9, 1.9)), "crate", tick=1)])
    b = missing.step([record(Strike(energy_j=1.0, sigma_m=0.2, point_m=(2.9, 2.9, 1.9)), "nowhere", tick=1)])
    assert (a.outcomes[0].code, b.outcomes[0].code) == (RefusalCode.NOT_ON_REGION, RefusalCode.NO_REGION)
    assert a.digest != b.digest
    assert _members(off) == _members(missing)


def test_a_sources_key_alone_moves_the_digest():
    fire = HeatSource((1.0, 1.0, 0.5), 0.3, FIRE_W)
    a, b = _sim(sources={"fire:a": fire}), _sim(sources={"fire:b": fire})
    assert a.step(()).digest != b.step(()).digest


# -- what it reuses ----------------------------------------------------------------------------------------------------


def _combined_bytes(sim: Simulation, tick: int) -> int:
    return combine(tick, world_of(sim).grid.topology_version, sim._digest.members()).nbytes


RAN_BYTES = 8  # member 5's trailer, whether the tick ran (O282): one u64, hashed every tick


def test_an_unchanged_member_reuses_its_digest_and_a_written_one_is_rehashed():
    sim = _sim()
    before = _members(sim)
    quiet = sim.step(())  # no window: nothing is rehashed; the tick's empty records cost only their trailer
    assert _members(sim) == before
    assert quiet.work.digest_bytes_hashed == RAN_BYTES + _combined_bytes(sim, 1)
    for _ in range(3):
        sim.step(())
    physics = sim.step(())  # tick 5: heat is handed temperature; with no fire, nothing else is written
    assert physics.physics
    grid = world_of(sim).grid
    assert physics.work.digest_bytes_hashed == grid.temperature.nbytes + RAN_BYTES + _combined_bytes(sim, 5)
    assert _members(sim) == before  # rehashed because it was written; at ambient with no fire, to the same bytes


# -- the registry is its source (§6) -----------------------------------------------------------------------------------


def test_a_planted_field_appears_in_storage_the_frame_the_snapshot_and_the_digest(monkeypatch):
    plain = _sim().step(()).digest  # before the plant: this world has no smoke
    smoke = FieldSpec("smoke", "float32", "1", "cells", True, True, (CONSTRUCTION, LOADER), 0.25)
    planted = (*fields.FIELDS[:-1], smoke, fields.FIELDS[-1])  # a cell field, before the region table
    monkeypatch.setattr(fields, "FIELDS", planted)
    sim = _sim()
    grid = world_of(sim).grid
    assert grid.field("smoke").dtype == np.float32
    assert (grid.field("smoke") == 0.25).all()
    frame = sim.frames.latest.cells
    assert list(frame.fields) == [f.name for f in fields.cell_fields()]
    assert np.array_equal(snapshot(frame)["smoke"], grid.field("smoke"))  # type: ignore[arg-type]  # drawn raw by name
    assert "smoke" in _members(sim)
    assert sim.step(()).digest != plain


def test_a_member_hashed_under_another_name_is_refused():
    held = MemberDigests()
    with pytest.raises(ValueError, match="was hashed as"):
        held.refresh("material", 0, lambda: record_member("records", ()))


def test_a_frame_holds_the_registrys_cell_fields_in_order():
    cells = _sim().frames.latest.cells
    shuffled = dict(reversed(list(cells.fields.items())))
    with pytest.raises(ValueError, match="in order"):
        dataclasses.replace(cells, fields=shuffled)


# -- the regions member (§9 member 4) ----------------------------------------------------------------------------------


BOX = {"name": "box", "primitives": [{"min_m": [0, 0, 0], "max_m": [0.4, 0.4, 0.4], "material": "wood"}]}


def test_a_region_an_imagine_record_names_moves_the_regions_member_in_its_tick():
    # Round 1 E2: member 4's key had no test that failed when it broke. An imagine record names a region inside its
    # tick's window, so that tick's digest has member 4 moved, and a checkpoint after it restores to the same work.
    sim = _sim()
    sim.step(())
    before = _members(sim)["regions"]
    assert imagine(sim, BOX, (2.4, 2.4, 0.0)).success
    assert _members(sim)["regions"] != before
    restored = Simulation.restore(sim.checkpoint(), tables={})
    assert [r.work for r in (sim.step(()), sim.step(()))] == [r.work for r in (restored.step(()), restored.step(()))]


def test_a_write_between_ticks_refuses_a_checkpoint_until_the_next_tick():
    # Delta DD1: until a tick ends, the live digest doesn't reflect a write made between ticks, so a checkpoint is
    # refused (a restore would count other work than the live run). Nothing shipped writes between ticks since every
    # input is a record (6b); a test still can, through Topology in a window of its own.
    sim = _sim()
    sim.step(())
    before = _members(sim)["regions"]
    grid = world_of(sim).grid
    budget = sim.limits.imagine
    judged = imagination.judge(grid, imagination.parse(BOX, (2.4, 2.4, 0.0), budget), budget)
    with grid.writing(writer=None):
        topology.apply(grid, imagination.requests(grid, judged))
    with pytest.raises(ValueError, match="after the next tick"):
        sim.checkpoint()
    sim.step(())  # the live run's member 4 follows: its key is the topology version, which the write moved
    checkpoint = sim.checkpoint()
    assert {m.name: m for m in checkpoint.members}["regions"] != before
    restored = Simulation.restore(checkpoint, tables={})
    assert [r.work for r in (sim.step(()), sim.step(()))] == [r.work for r in (restored.step(()), restored.step(()))]


def test_a_regions_solidity_is_in_its_member():
    # Round 1 W2: a region's solid flag decides whether a strike is refused, so the digest must see it.
    sim = _sim()
    grid = world_of(sim).grid
    flipped = {n: RegionEntry(r.id, r.footprint, not r.solid) for n, r in grid.regions.items()}
    twin = MaterialGrid(
        grid.dx, grid.shape, grid.materials, channels={f.name: grid.field(f.name) for f in fields.cell_fields()},
        regions=flipped, debris=grid.debris,
    )  # fmt: skip
    assert _regions_member(twin) != _regions_member(grid)


def _regions_member(grid: MaterialGrid) -> Member:
    held = StateDigest()
    held.rest(grid, SourceExposure({}, tick=1), (), fuel=no_fuel().snapshot())
    return {m.name: m for m in held.members()}["regions"]


def test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints():
    # Round 1 of the mass ledger (Determinism N2, Wire's deletion probe): a field the registry marks digested is a
    # state member, and one it marks saved is carried by a checkpoint, so a new field (the debris pool, its air fill)
    # can't be added to one and left out of the other. Cell fields ride in the checkpoint's `fields`; the region
    # table and the debris in their own slots; the sources are §9's own rows, not registry fields.
    # Both ways (delta 1, Determinism X1): a member named for a registry field is one it marks digested, and a saved
    # cell field is one the checkpoint's `fields` holds.
    sim = _sim()
    checkpoint = sim.checkpoint()
    # A fuel table is digested column by column (member 10), each member named `<table>.<column>`.
    members = {m.name.partition(".")[0] if m.name.startswith("fuel_") else m.name for m in checkpoint.members}
    live = [f for f in fields.FIELDS if not f.reserved]
    digested = {f.name for f in live if f.digested}
    assert digested <= members
    assert members & {f.name for f in fields.FIELDS} <= digested
    fuel = dict.fromkeys(("fuel_objects", "fuel_segments", "fuel_nodes"), "fuel")
    slot = {"regions": "regions", "debris_pool": "debris", "air_fill": "debris", **fuel}  # each non-cell field's slot
    slots = {f.name for f in dataclasses.fields(checkpoint)}
    cells = {f.name for f in fields.cell_fields()}
    assert all(f.name in checkpoint.fields if f.name in cells else slot.get(f.name) in slots for f in live if f.saved)


# -- member 10, the fuel store (6.0b's digest commit, O219) -----------------------------------------------------------


def _fuel(members: Mapping[str, Member]) -> dict[str, Member]:
    return {name: m for name, m in members.items() if name.startswith("fuel_")}


def test_member_10_is_every_fuel_column_in_table_order_then_the_store_record_last():
    store = no_fuel()
    names = [name for name, _ in fuel_members(store.snapshot())]
    t = store.tables
    columns = [f"{table}.{c}" for table, cols in (("fuel_objects", t.objects), ("fuel_segments", t.segments),
               ("fuel_nodes", t.nodes)) for c in cols]  # fmt: skip
    assert names == [*columns, FUEL_STORE]
    assert list(_members(_sim()))[-len(names) :] == names  # after the body members, 6 to 9


def test_the_store_record_holds_the_counter_the_surface_and_the_version():
    snap = no_fuel().snapshot()
    (store,) = [make for name, make in fuel_members(snap) if name == FUEL_STORE]
    assert store().member == record_member(FUEL_STORE, [(1, 0.0, 0)]).member


def test_every_fuel_free_world_of_one_catalogue_digests_member_10_alike_and_its_other_members_ignore_the_store():
    """Ao2 (O290): every world holds a store, so two fuel-free worlds of one catalogue hash the same member 10 however
    they differ elsewhere; and a store of another chemistry (its nodes' density another width) moves member 10
    alone: no member before it reads the store."""
    shipped, here = _members(_sim()), _members(_sim(dx_m=0.1))
    assert _fuel(shipped) == _fuel(here)
    assert shipped["material"] != here["material"]
    other = _members(_sim(fuel=empty_store()))
    assert len(COMPONENTS) > 0  # the shipped chemistry has none: the density columns differ in width
    moved = {name for name in shipped if shipped[name] != other[name]}
    assert moved == {"fuel_nodes.density"}


def test_a_world_with_fuel_moves_member_10_and_a_rest_that_leaves_the_store_rehashes_none_of_it():
    """Member 10 is keyed on the store's version (sim_core §9): construction's commit moved it, and a rest after,
    which changes no fuel, reuses every one of its digests (the stepped path is the next test's)."""
    sim = Simulation.from_documents(fuelled_documents(SIX_STICKS), dx_m=0.2, config=T3, needs=no_needs(T3))
    empty = Simulation.from_documents(fuelled_documents([]), dx_m=0.2, config=T3, needs=no_needs(T3))
    before = _fuel(_members(sim))
    assert {n for n in before if before[n] != _fuel(_members(empty))[n]} == set(before)  # every part, even the kinds
    held = StateDigest()
    world = world_of(sim)
    held.rest(world.grid, SourceExposure({}, tick=1), (), fuel=world.fuel)
    assert held.rest(world.grid, SourceExposure({}, tick=1), (), fuel=world.fuel) == 0
    snap = world.fuel
    moved = dataclasses.replace(snap, version=snap.version + 1)
    assert held.rest(world.grid, SourceExposure({}, tick=1), (), fuel=moved) > 0  # the key moved: rehashed
    after = _fuel({m.name: m for m in held.members()})
    assert {n for n in after if after[n] != before[n]} == {FUEL_STORE}  # only the version's own record moved


def test_ticks_that_leave_the_store_rehash_none_of_member_10_and_a_restore_steps_on_bit_for_bit(monkeypatch):
    """Review Er2, Dr2, on the shipped path (`Simulation.step`): with fuel in the store, a tick that changes no fuel
    rehashes no part of member 10, live or restored from a checkpoint with its documents, and the restored run steps
    to the live run's digests and byte counts."""
    docs = fuelled_documents(SIX_STICKS)
    live = Simulation.from_documents(docs, dx_m=0.2, config=T3, needs=no_needs(T3))
    for _ in range(3):
        live.step(())
    restored = Simulation.restore(live.checkpoint(), documents=docs, tables={})
    rehashed: list[int] = []
    spied = StateDigest._fuel

    def spy(self: StateDigest, fuel: FuelSnapshot) -> int:
        rehashed.append(spied(self, fuel))
        return rehashed[-1]

    monkeypatch.setattr(StateDigest, "_fuel", spy)
    ahead = [(r.digest, r.work.digest_bytes_hashed) for r in (live.step(()) for _ in range(7))]
    behind = [(r.digest, r.work.digest_bytes_hashed) for r in (restored.step(()) for _ in range(7))]
    assert ahead == behind
    assert rehashed == [0] * 14
