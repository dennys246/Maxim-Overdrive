"""Guards for mechanisms whose deletion no other test noticed (5b PR 2's review round, Executor S1 to S9 and its NITs;
`docs/design/reviews/bodies_code/pr2_state/executor.md`). Each test names the plant that turns it red: the mechanism
deleted or inverted, run with the rest of the tree as it is.

The alley fixture and the helpers are `tests/test_bodies.py`'s: a body joins at (600, 2000, 400) mm, the floor's top is
at 400 mm and `wall_south`'s north face at y = 400 mm.
"""

from __future__ import annotations

import copy
import dataclasses
import hashlib
import struct
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest

from simcore.core import acts, physics
from simcore.core.body import digest_rows
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.spec import SHOULDERS
from simcore.core.body.store import BODY_FIELDS, Body, BodyField, Points
from simcore.core.exposure import Exposure
from simcore.core.grid import MaterialGrid
from simcore.core.imagination import Imagine
from simcore.core.items import Item
from simcore.core.kindle import Pilot
from simcore.core.law import STATELESS, Changes, LawInputs, LawState
from simcore.core.lines import AgentFailed, AgentReady
from simcore.core.refusals import RefusalCode
from simcore.core.scene import Box
from simcore.core.simulation import T3, Simulation
from simcore.core.tick_digest import array_member
from tests._log import WALL_POINT, act, documents, join, record, start
from tests._needs import probe_registry
from tests._sim import world_of
from tests.test_bodies import (
    _POST,
    FLOOR_Z,
    SPAWN,
    _actor,
    _at,
    _events,
    _joined,
    _one,
    _quiet,
    _step,
    _walked,
    _world,
    sim_documents,
)

_LEG = Imagine("leg", (1.8, 2.3, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))  # on the detour's first leg
_FAR = (3000, 2000)


def _body(sim: Simulation, actor: int = 1) -> Body:
    return sim._body.bodies.rows[actor]


def _until(sim: Simulation, kind: str, limit: int = 12) -> bool:
    """Step until a published frame carries an event of ``kind`` for actor 1, within ``limit`` ticks."""
    for _ in range(limit):
        sim.step([])
        if any(e.kind == kind and e.actor_id == 1 for e in _events(sim)):
            return True
    return False


def _detoured(sim: Simulation) -> int:
    """Walk toward ``_FAR``, block the straight line with ``_POST``, and let the body replan round it (north of the
    post, measured): returns the path version after that replan."""
    _joined(sim)
    assert _one(sim, acts.MoveTo(_FAR), seq=1).success
    _step(sim, record(_POST, "post", tick=sim.tick, seq=1, actor=9))
    _quiet(sim, 8)
    body = _body(sim)
    assert (body.motion, body.replanned, body.path_version) == (2, True, 2)
    return body.path_version


# -- paths: replan once, then blocked (tile §2.3; Executor S1) ---------------------------------------------------------


def test_a_second_block_ends_a_replanned_path_even_when_a_route_is_still_open():
    """Plants: replan on every block (``if False:`` for the once-rule) and the body detours south and keeps walking;
    drop the version bump when a plan fails and ``path_version`` stays 2 (both red)."""
    sim = _world()
    version = _detoured(sim)
    assert _step(sim, record(_LEG, "leg", tick=sim.tick, seq=2, actor=9)).outcomes[0].success  # south stays open
    assert _until(sim, "path_blocked")
    body = _body(sim)
    assert (body.motion, body.path_state, body.path_version) == (0, 3, version + 1)


# -- move's precedence (tile §2.3; Executor S2) ------------------------------------------------------------------------


def test_a_null_direction_leaves_a_path_walking_and_a_direction_cancels_it():
    """Plants: ``move {dir: null}`` clears a path too, and the body stops (red); a direction leaves ``path_state``
    walking (red)."""
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo((1500, 2000)), seq=1).success
    assert _one(sim, acts.Move(None), seq=2).success
    assert (_actor(sim, 1)["motion"], _actor(sim, 1)["path_state"]) == (2, 1)
    assert _until(sim, "arrived")
    assert _one(sim, acts.MoveTo(_FAR), seq=3).success
    assert _one(sim, acts.Move((0, 1)), seq=4).success
    assert (_actor(sim, 1)["motion"], _actor(sim, 1)["path_state"]) == (1, 0)


# -- posture replans a live path (checklist §3.2; Executor S3) ---------------------------------------------------------


def test_a_posture_change_replans_a_live_path_on_its_grid():
    """Plant: drop posture's replan, and ``path_version`` doesn't move (red)."""
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo(_FAR), seq=1).success
    version = _body(sim).path_version
    assert _one(sim, acts.Posture("crouch"), seq=2).success
    body = _body(sim)
    assert (body.motion, body.path_version) == (2, version + 1)


# -- kindle: the target's depth, the pilot's covered ticks and the ceilings (tile §3.2; Executor S5, N3) --------------


def _at_wall(sim: Simulation) -> None:
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)


def test_a_kindle_deeper_than_50_mm_inside_a_wall_is_not_on_its_surface():
    """Plant: every point inside a box counts as near its surface, and 60 mm deep is accepted (red)."""
    sim = _world()
    _at_wall(sim)
    deep = (WALL_POINT[0], WALL_POINT[1] - 60, WALL_POINT[2])
    assert _one(sim, acts.Kindle(deep, 30), seq=2).code is RefusalCode.NOT_ON_SURFACE
    shallow = _one(sim, acts.Kindle((WALL_POINT[0], WALL_POINT[1] - 40, WALL_POINT[2]), 30), seq=3)
    assert (shallow.success, shallow.region) == (True, "wall_south")


def test_a_pilot_covers_exactly_its_duration_and_ends_in_the_tick_after_its_last():
    """[apply, apply + duration): plant ``end_tick = apply + duration - 1``, and the frame's end tick is one short
    (red)."""
    sim = _world()
    _at_wall(sim)
    applied = sim.tick
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=2).success
    assert sim.frames.latest.bodies.pilots["end_tick"].tolist() == [applied + 30]
    while sim.tick < applied + 30:
        sim.step([])
        assert len(sim._body.pilots.live) == 1, sim.tick - 1
    assert list(world_of(sim).sources) == ["pilot:1"]
    sim.step([])  # the end tick: it ends here, in the motion step
    assert sim._body.pilots.live == {}
    assert dict(world_of(sim).sources) == {}  # Executor delta S4: its 500 kW sphere goes with it
    assert any(e.kind == "pilot_ended" for e in _events(sim))


def test_a_kindle_of_exactly_the_item_s_maximum_applies():
    """The torch's 60 s at 100 ms is 600 ticks (601 is ``over_item_max``, tests/test_bodies.py). Plant: ``>=`` for
    ``>`` in the item's maximum, and 600 is refused (red)."""
    sim = _world()
    _at_wall(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 600), seq=2).success


def test_an_igniter_whose_radius_is_under_the_world_s_floor_is_out_of_range():
    """The world's floor holds the item's own values: the item format keeps a torch at 0.2 m or more, so this is a
    world whose ``min_radius_m`` (0.35 m) is past the torch's 0.3 m. Plant: drop the radius half of the check, and
    the torch lights (red)."""
    docs = documents()
    actions: Any = copy.deepcopy(docs.actions)
    actions["kindle"]["min_radius_m"] = 0.35
    sim = start(dataclasses.replace(docs, actions=actions))
    _at_wall(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=2).code is RefusalCode.OUT_OF_RANGE


def test_a_restrike_wait_that_is_not_whole_ticks_rounds_up():
    """tile §3.2: the igniter is not ready again until its whole restrike has passed, so a wait between ticks rounds
    up. The torch's 5 s is 50 ticks either way (Executor N3: an equivalent mutant on the shipped data), so this torch
    waits 5.05 s, 51 ticks. Plant: round down, and it waits 50 (red)."""
    docs = sim_documents(_world())
    torch: Any = copy.deepcopy(docs.item_types["torch"])
    torch["acts"][0]["restrike_s"] = 5.05
    sim = start(dataclasses.replace(docs, item_types={**docs.item_types, "torch": torch}))
    _at_wall(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=2).success
    assert sim._body.pilots.live[1].restrike_ticks == 51


# -- the digest's rows: every field that decides a later tick (sim_core §9; Executor S6, S7) ---------------------------


def _other(value: object) -> Any:
    """A value of ``value``'s field that no present one equals."""
    if value is None:
        return (7, 7)
    if isinstance(value, bool):
        return not value
    if isinstance(value, int):
        return value + 1
    if isinstance(value, str):
        return value + "x"
    assert isinstance(value, tuple), value
    if not value or isinstance(value[0], tuple):
        return (*value, (7, 7))
    return (value[0] + 1, *value[1:])


_BODY = Body(1, 1, "k", (600, 2000, 400), (1000, 0), (0, 0), 1, 0, 0, 0, 1, (1, 2, 3), (4, 5, 6))
_ITEM = Item(1, 1, 0, (600, 2000, 400), 0)
_PILOT = Pilot(1, 2, 3, (1500, 400, 1200), 10, 40, 50)


def _state(**tables: object) -> Any:
    pilots = SimpleNamespace(live={}, ready={}, version=0)
    items = SimpleNamespace(rows={}, next_item_id=1, rested_version=0, version=0)
    bodies = SimpleNamespace(rows={}, last_actor_id=0, version=0)
    needs = NeedRegistry(tick_us=T3.tick_us)  # no need: member 8 has its own guard (test_needs)
    points = Points({f.name: {} for f in needs.fields})  # tissue's skin, a body law's field, is always registered
    base = {"pilots": pilots, "items": items, "bodies": bodies, "needs": needs, "points": points}
    return SimpleNamespace(**{**base, **tables})


def _rows(state: Any) -> list[object]:
    return [rows() for _, _, rows in digest_rows.members(cast(Any, state))]


@pytest.mark.parametrize("name", [f.name for f in dataclasses.fields(Body)])
def test_every_body_field_reaches_its_digest_row(name):
    """Plants: drop ``waypoints``, ``replanned`` or any other field from member 7's row (red)."""
    changed = dataclasses.replace(_BODY, **{name: _other(getattr(_BODY, name))})
    one = _state(bodies=SimpleNamespace(rows={1: _BODY}, last_actor_id=1, version=1))
    two = _state(bodies=SimpleNamespace(rows={1: changed}, last_actor_id=1, version=1))
    assert _rows(one) != _rows(two)


@pytest.mark.parametrize("name", [f.name for f in dataclasses.fields(Item)])
def test_every_item_field_reaches_its_digest_row(name):
    changed = dataclasses.replace(_ITEM, **{name: _other(getattr(_ITEM, name))})
    one = _state(items=SimpleNamespace(rows={1: _ITEM}, next_item_id=2, rested_version=0, version=1))
    two = _state(items=SimpleNamespace(rows={1: changed}, next_item_id=2, rested_version=0, version=1))
    assert _rows(one) != _rows(two)


@pytest.mark.parametrize("name", [f.name for f in dataclasses.fields(Pilot)])
def test_every_pilot_field_and_each_ready_tick_reach_their_digest_row(name):
    """Plant: drop the ready ticks from member 6's rows (red, below)."""
    changed = dataclasses.replace(_PILOT, **{name: _other(getattr(_PILOT, name))})
    one = _state(pilots=SimpleNamespace(live={1: _PILOT}, ready={}, version=1))
    two = _state(pilots=SimpleNamespace(live={1: changed}, ready={}, version=1))
    assert _rows(one) != _rows(two)
    early = _state(pilots=SimpleNamespace(live={}, ready={1: 50}, version=1))
    late = _state(pilots=SimpleNamespace(live={}, ready={1: 51}, version=1))
    assert _rows(early) != _rows(late)


@pytest.mark.parametrize(
    ("table", "counter"), [("bodies", "last_actor_id"), ("items", "next_item_id"), ("items", "rested_version")]
)
def test_each_table_s_counter_reaches_its_digest_row(table, counter):
    one, two = _state(), _state()
    setattr(getattr(two, table), counter, getattr(getattr(two, table), counter) + 1)
    assert _rows(one) != _rows(two)


def test_a_pilot_that_differs_only_in_its_intent_changes_the_next_tick_s_digest():
    """Member 6 is rehashed on the pilots' version. The two runs differ only in the kindle's ``seq``, so the tick
    after it differs in member 6 alone. Plant: no version bump in `Pilots.commit`, and member 6 is never rehashed
    (red)."""
    after = []
    for seq in (2, 3):
        sim = _world()
        _at_wall(sim)
        assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=seq).success
        after.append(sim.step([]).digest)
    assert after[0] != after[1]


@pytest.mark.parametrize(
    "lines",
    [
        (AgentFailed(apply_tick=2, actor_id=1, npc="runner_a", reason="hung"),
         AgentFailed(apply_tick=2, actor_id=1, npc="runner_a", reason="crashed")),
        (AgentReady(apply_tick=2, actor_id=1, npc="runner_a"), AgentReady(apply_tick=2, actor_id=2, npc="runner_b")),
    ],
    ids=["reason", "actor"],
)  # fmt: skip
def test_a_lifecycle_line_s_actor_and_reason_reach_its_tick_s_digest(lines):
    """O221 R3's member-5 row. Plant: `simulation._lifecycle` returns None, and the two ticks digest alike (red)."""
    digests = []
    for line in lines:
        sim = _world()
        _step(sim, join(1, tick=1, key="runner_a"), join(2, tick=1, key="runner_b"))
        digests.append(_step(sim, line).digest)
    assert digests[0] != digests[1]


# -- a tick that raises changes no body (sim_core §4; Executor S9) -----------------------------------------------------


class _Armed:
    """A per-substep law that raises once armed: the tick's physics fails after its records and motion applied."""

    name = "heat"  # registered as heat, as tests/test_simulation.py's _Raises is; it never gets heat's token
    version = 1
    cadence = physics.DEFAULT_LAWS[1].cadence
    reads = ("material", "temperature")
    writes = ("temperature",)
    bound_reads = ()
    store_reads = ()
    armed = False

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        return LawInputs()

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return float("inf")

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        if self.armed:
            raise RuntimeError("planted")
        return Changes()


def test_a_tick_whose_physics_raises_leaves_the_bodies_items_and_pilots_as_they_were():
    """Plant: commit the body drafts inside the window, after the motion step, and the move, the kindle and the
    torch's charge survive the rolled-back tick (red)."""
    law = _Armed()
    sim = start(documents(), laws=(physics.DEFAULT_LAWS[0], law, physics.DEFAULT_LAWS[2]))
    _at_wall(sim)
    while sim.tick % sim.config.physics_every:
        sim.step([])
    state = sim._body
    before = (state.bodies.rows, state.items.rows, state.pilots.live, state.pilots.ready, sim.frames.latest.sequence)
    law.armed = True
    batch = [act(acts.Kindle(WALL_POINT, 30), tick=sim.tick, seq=2), act(acts.Move((1, 0)), tick=sim.tick, seq=3)]
    with pytest.raises(RuntimeError, match="planted"):
        _step(sim, *batch)
    state = sim._body
    after = (state.bodies.rows, state.items.rows, state.pilots.live, state.pilots.ready, sim.frames.latest.sequence)
    assert after == before


# -- drop, grab and reach at their edges (Executor N1, N2, N5) ---------------------------------------------------------


def test_a_drop_past_the_world_s_extent_is_space_taken():
    """At x = 600 mm the alley has no north wall, so y = -100 mm wrapped to the last row would be open. Plant: drop the
    extent guard, and the drop applies outside the world (red)."""
    sim = _world()
    _joined(sim)
    _walked(sim, (600, 300), seq=1)
    refused = _one(sim, acts.Drop((600, -100, 1000)), seq=2)
    assert (refused.code, refused.field) == (RefusalCode.SPACE_TAKEN, "point_mm")
    assert _one(sim, acts.Drop((600, 100, 1000)), seq=3).success


def test_a_grab_matches_an_item_within_its_radius_and_50_mm_of_its_centre():
    """The torch's head is 25 mm: resting on the floor, its centre is 25 mm up, and a point 75 mm above that centre
    takes it while one 76 mm above doesn't. Plants: no margin, or the rest point for the centre (both red)."""
    x, y = SPAWN[0] + 300, SPAWN[1]
    for up, code in ((76, RefusalCode.NO_ITEM), (75, None)):
        sim = _world(holding=None, items=[_at(x)])
        _joined(sim)
        assert _one(sim, acts.Posture("crouch"), seq=1).success
        assert _one(sim, acts.Grab((x, y, FLOOR_Z + 25 + up)), seq=2).code is code


def test_reach_runs_from_either_shoulder():
    """Standing at the spawn facing +x, at shoulder height: the edge on each side is that side's shoulder plus the
    reach, and a millimetre past it is out. Plant: reach from the first shoulder alone, and one side is out (red)."""
    sim = _world(holding=None)
    _joined(sim)
    posture = sim._body.content.posture(_body(sim))
    lateral = sorted(posture.poses["joints"][name].at_um[1] for name in SHOULDERS)
    height = posture.poses["joints"][SHOULDERS[0]].at_um[2]
    z = SPAWN[2] + height // 1000
    seq = 0
    for side in lateral:
        edge = (abs(side) + posture.reach_um) // 1000
        sign = 1 if side > 0 else -1
        for past, code in ((0, RefusalCode.NO_ITEM), (1, RefusalCode.OUT_OF_REACH)):
            seq += 1
            point = (SPAWN[0], SPAWN[1] + sign * (edge + past), z)
            assert _one(sim, acts.Grab(point), seq=seq).code is code, (side, past)


# -- the quiet tick and a checkpoint with a ready tick (Executor N4, N6) -----------------------------------------------


def test_resting_items_that_have_rested_leave_the_next_ticks_quiet():
    """tile §4: a tick with nothing to do publishes nothing. Plant: no ``rested_version`` stamp in the motion step,
    and every tick with a resting item runs and publishes (red). No body joins: tissue steps a body every tick."""
    sim = _world()
    sim.step([])  # the scene's items rest on the first tick
    sequence = sim.frames.latest.sequence
    _quiet(sim, 3)
    assert sim.frames.latest.sequence == sequence


def test_a_checkpoint_holding_a_ready_tick_restores_to_the_live_run():
    """Plant: drop the ready ticks from the body snapshot, and the restore's member check refuses it (red)."""
    sim = _world()
    _at_wall(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 1), seq=2).success
    sim.step([])  # its one covered tick is over: it ends, and its actor waits for the restrike
    assert sim._body.pilots.ready
    restored = Simulation.restore(sim.checkpoint(), documents=sim_documents(sim), tables={})
    assert [sim.step([]).digest for _ in range(3)] == [restored.step([]).digest for _ in range(3)]


def _with_level(level: float) -> Any:
    registry = probe_registry()
    values = {f.name: {1: np.array([level if f.name == "probe.level" else 0.0])} for f in registry.fields}
    return _state(needs=registry, points=Points(values))


def test_member_8_carries_each_body_s_store_values_to_the_last_bit():
    """Determinism F1 (PR 3a's review): a store one ulp apart moves its member 8 array (the next test holds the
    hashed bytes); a dropped body or a rounded value would not (plants: ``_points`` hashing no values, or rounding to
    three places, both red)."""
    hashed = {name: make() for name, _, make in digest_rows.members(cast(Any, _with_level(9.9)))}
    assert hashed["probe.level"] == array_member("probe.level", np.array([9.9], dtype="<f8"))
    assert _rows(_with_level(9.9)) != _rows(_with_level(float(np.nextafter(9.9, 0.0))))


def test_member_8_orders_its_bodies_by_actor_id_whatever_order_the_store_holds_them_in():
    """O275: member 8 carries no actor ids (they are member 7's), so its body order alone joins the two; every other
    member 8 test holds one body (delta-1 Executor N2). The points are a stand-in that keeps its rows unsorted:
    ``Points`` sorts them itself, which hid a ``_points`` without its own sort (delta 3 Executor N1). Plants:
    ``sorted(rows, reverse=True)``, or no sort, in ``_points`` (red)."""
    registry = probe_registry()
    levels = {2: 20.0, 1: 10.0, 3: 30.0}  # the store's insertion order is not the actor order
    values = {
        f.name: {a: np.array([v if f.name == "probe.level" else 0.0]) for a, v in levels.items()}
        for f in registry.fields
    }
    points = SimpleNamespace(values=values, version=lambda f: 0)
    hashed = {name: make() for name, _, make in digest_rows.members(cast(Any, _state(needs=registry, points=points)))}
    assert hashed["probe.level"] == array_member("probe.level", np.array([10.0, 20.0, 30.0], dtype="<f8"))


def test_a_digested_body_points_field_of_another_dtype_is_refused_at_registration():
    """O275: member 8 is one `<f8` array per digested field, so a body law's field of any other dtype is refused when
    the registry is built, never hashed in another form. Plant: drop the check (red: the registry builds)."""
    (skin,) = BODY_FIELDS
    single = BodyField(dataclasses.replace(skin.spec, dtype="float32"), skin.site_set)
    with pytest.raises(ValueError, match="not <f8"):
        NeedRegistry(tick_us=T3.tick_us, body=(single,))


def test_member_8_s_row_is_its_golden_bytes_in_a_live_run():
    """One member 8 field as the tick digest hashes it, its bytes written out here: actor 1's level, 10 g at its
    join, one `<f8` value (O275)."""
    sim = start(needs=probe_registry())
    (joined,) = sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes
    assert joined.success, joined
    member = {m.name: m for m in sim.checkpoint().members}["probe.level"]
    expected = struct.pack("<d", 10.0)  # its one value: which body it is, is member 7's
    assert (member.dtype, member.shape, member.digest) == ("<f8", (1,), hashlib.sha256(expected).digest())
