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
from simcore.core.grid import MaterialGrid
from simcore.core.intents import Ignite, Strike
from simcore.core.refusals import RefusalCode
from simcore.core.regions import RegionEntry
from simcore.core.simulation import T3, Simulation
from simcore.core.tick_digest import (
    REFUSAL_NUMBER,
    SCHEME,
    Member,
    MemberDigests,
    StateDigest,
    array_member,
    combine,
    record_member,
)
from simcore.core.world import HeatSource, World
from simcore.protocol.encoding import snapshot
from tests._sim import imagine, no_needs, record, world_of
from tests.test_determinism import FIRE_W, LIMITS, MATERIALS, SCENE

IGNITE = Ignite(power_w=FIRE_W, radius_m=0.3)


def _sim(dx_m: float = 0.2, sources: Mapping[str, HeatSource] | None = None) -> Simulation:
    world = World(SCENE.build(MATERIALS, dx_m=dx_m), limits=LIMITS, sources=sources)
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
# field, registered in every world, then member 8 as `<f8` arrays, O275); a change is a digest break (sim_core.md §12).
GOLDEN_TICK_1 = "d73c1aa5bbbe2bb4598e7ca9f8469e8f087cfba208dcc02cea55d54003c534fe"


def test_the_digest_of_one_tick_is_its_golden_bytes():
    sim = _sim()
    report = sim.step([record(IGNITE, "crate", tick=1)])
    assert report.digest.hex() == GOLDEN_TICK_1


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


def test_an_unchanged_member_reuses_its_digest_and_a_written_one_is_rehashed():
    sim = _sim()
    before = _members(sim)
    quiet = sim.step(())  # no window: nothing is rehashed, the tick's empty records cost no byte
    assert _members(sim) == before
    assert quiet.work.digest_bytes_hashed == _combined_bytes(sim, 1)
    for _ in range(3):
        sim.step(())
    physics = sim.step(())  # tick 5: heat is handed temperature; with no fire, nothing else is written
    assert physics.physics
    grid = world_of(sim).grid
    assert physics.work.digest_bytes_hashed == grid.temperature.nbytes + _combined_bytes(sim, 5)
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
    restored = Simulation.restore(sim.checkpoint())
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
    restored = Simulation.restore(checkpoint)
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
    held.rest(grid, SourceExposure({}, tick=1), ())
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
    members = {m.name for m in checkpoint.members}
    live = [f for f in fields.FIELDS if not f.reserved]
    digested = {f.name for f in live if f.digested}
    assert digested <= members
    assert members & {f.name for f in fields.FIELDS} <= digested
    slot = {"regions": "regions", "debris_pool": "debris", "air_fill": "debris"}  # each non-cell field's slot
    slots = {f.name for f in dataclasses.fields(checkpoint)}
    cells = {f.name for f in fields.cell_fields()}
    assert all(f.name in checkpoint.fields if f.name in cells else slot.get(f.name) in slots for f in live if f.saved)
