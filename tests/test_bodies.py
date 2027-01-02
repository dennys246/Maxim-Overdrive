"""Bodies, held things and their acts on the shipped path (`bodies.md` §2 to §6; `tile_and_client.md` §2.3, §3):
each case is records through `Simulation.step`, read back from the published frame's bodies part, so what is tested
is what a client and the digest see.

The alley fixture (`tests/fixtures/scenes/alley_box.yaml`): the `runner` spawn at (600, 2000, 400) mm, holding a
torch; an extinguisher resting at (3000, 1200, 400) mm; the floor's top at 400 mm. The human archetype's crouched
reach ends about 0.425 m ahead of its feet on the floor (measured); standing, the floor is out of reach (O194 R4).
"""

from __future__ import annotations

import copy
import dataclasses
import itertools
from collections.abc import Sequence
from typing import Any

import numpy as np
import pytest

from simcore.core import acts
from simcore.core.acts import ActionRefused
from simcore.core.applier import Outcome
from simcore.core.body import held, motion, stage2
from simcore.core.body.store import HELD, NO_PATH
from simcore.core.body.world import Event
from simcore.core.config import T3
from simcore.core.imagination import Imagine
from simcore.core.intents import Ignite, Record, Strike
from simcore.core.kindle import target
from simcore.core.lines import AgentFailed, AgentReady, Join, Leave
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Box
from simcore.core.simulation import Simulation, TickReport
from simcore.core.world import HeatSource
from tests._log import INSTANCE, WALL_POINT, act, documents, join, record, start
from tests._sim import no_needs, world_of

SPAWN = (600, 2000, 400)
FLOOR_Z = 400
_BLOCK = Imagine("block", (0.4, 1.8, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))  # on the spawn


def _world(*, holding: str | None = "torch", items: Sequence[dict[str, Any]] | None = None) -> Simulation:
    """The alley, its spawn holding ``holding`` and its resting items ``items`` (the fixture's when None)."""
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    if holding is None:
        del scene["spawns"][0]["holding"]
    else:
        scene["spawns"][0]["holding"] = holding
    if items is not None:
        scene["items"] = list(items)
    return start(dataclasses.replace(docs, scene=scene))


def _at(x_mm: int, y_mm: int = SPAWN[1], z_mm: int = FLOOR_Z, kind: str = "torch") -> dict[str, Any]:
    return {"type": kind, "at_m": [x_mm / 1000, y_mm / 1000, z_mm / 1000]}


def _step(sim: Simulation, *records: Record) -> TickReport:
    return sim.step(sorted(records, key=lambda r: r.key))


def _codes(report: TickReport) -> list[RefusalCode | None]:
    return [o.code for o in report.outcomes]


def _actor(sim: Simulation, actor: int) -> dict[str, Any]:
    t = sim.frames.latest.bodies.actors
    (row,) = np.flatnonzero(t["actor_id"] == actor)
    return {name: column[row].tolist() for name, column in t.items()}


def _items(sim: Simulation) -> list[dict[str, Any]]:
    t = sim.frames.latest.bodies.items
    return [{name: column[i].tolist() for name, column in t.items()} for i in range(len(t["item_id"]))]


def _events(sim: Simulation) -> tuple[Event, ...]:
    return sim.frames.latest.bodies.events


def _joined(sim: Simulation, actor: int = 1, *, key: str = "runner_a") -> None:
    assert _codes(_step(sim, join(actor, tick=sim.tick, key=key))) == [None]


def _quiet(sim: Simulation, ticks: int) -> None:
    for _ in range(ticks):
        sim.step([])


def _one(sim: Simulation, action: acts.BodyAct | acts.HeldAct, *, seq: int, actor: int = 1) -> Outcome:
    (outcome,) = _step(sim, act(action, tick=sim.tick, seq=seq, actor=actor)).outcomes
    return outcome


def _walked(sim: Simulation, target: tuple[int, int], *, seq: int, actor: int = 1, limit: int = 60) -> int:
    """Walk ``actor`` to ``target`` and return the tick it arrived at."""
    assert _one(sim, acts.MoveTo(target), seq=seq, actor=actor).success
    for _ in range(limit):
        sim.step([])
        if any(e.kind == "arrived" and e.actor_id == actor for e in _events(sim)):
            return sim.tick - 1
    raise AssertionError(f"actor {actor} never arrived at {target}")


# -- join and leave (bodies.md §6.2) -----------------------------------------------------------------------------------


def test_a_join_enters_at_its_spawn_holding_its_spawn_s_item_and_scene_items_rest():
    sim = _world()
    _joined(sim)
    body = _actor(sim, 1)
    assert (body["pos_mm"], body["posture"], body["motion"]) == (list(SPAWN), 1, 0)
    torch, extinguisher = sorted(_items(sim), key=lambda i: i["holder"], reverse=True)
    assert (torch["holder"], body["held"]) == (1, torch["item_id"])
    assert torch["pos_mm"] == body["pos_mm"]  # a held item is where its holder is
    assert (extinguisher["holder"], extinguisher["pos_mm"]) == (0, [3000, 1200, FLOOR_Z])
    assert extinguisher["charge"] == 2000  # its consumable's capacity, in grams


def test_a_join_for_an_archetype_the_world_lacks_has_no_spawn():
    sim = _world()
    ghost = dataclasses.replace(join(1, tick=sim.tick, key="a"), archetype="ghost")
    assert _codes(_step(sim, ghost)) == [RefusalCode.NO_SPAWN]


def test_a_join_is_refused_by_id_then_spawn_then_space_and_changes_nothing():
    sim = _world(holding=None)  # no torch left at the spawn when its bodies leave, for the block to bury (O262)
    _joined(sim)
    before = sim.frames.latest.bodies
    elsewhere = dataclasses.replace(join(1, tick=sim.tick, key="again"), spawn="nowhere")
    assert _codes(_step(sim, elsewhere)) == [RefusalCode.DUPLICATE_ID]  # the id first, whatever else is wrong
    nowhere = dataclasses.replace(join(2, tick=sim.tick, key="b"), spawn="nowhere")
    assert _codes(_step(sim, nowhere)) == [RefusalCode.NO_SPAWN]
    after = sim.frames.latest.bodies
    assert all(np.array_equal(after.actors[c], before.actors[c]) for c in before.actors)
    assert sim.last_actor_id == 2  # a refused join still spends its id: the host stamped it
    # Bodies don't block each other (tile §2.3's one blocked predicate reads solid cells): a second body may join at
    # an occupied spawn, and a solid there refuses it. The solid goes in once both have left (O262: an imagine that
    # would block a standing body is refused).
    assert _codes(_step(sim, join(3, tick=sim.tick, key="c"))) == [None]
    assert _codes(_step(sim, Leave(apply_tick=sim.tick, actor_id=1), Leave(apply_tick=sim.tick, actor_id=3))) == [
        None,
        None,
    ]
    assert _codes(_step(sim, record(_BLOCK, "block", tick=sim.tick, seq=1, actor=9))) == [None]
    assert _codes(_step(sim, join(4, tick=sim.tick, key="d"))) == [RefusalCode.SPACE_TAKEN]


def test_a_leave_drops_what_it_held_at_its_feet_and_an_act_in_its_tick_finds_no_body():
    sim = _world()
    _joined(sim)
    report = _step(sim, Leave(apply_tick=sim.tick, actor_id=1), act(acts.Gaze(0, 0), tick=sim.tick, seq=1))
    assert _codes(report) == [None, RefusalCode.NO_BODY]
    assert len(sim.frames.latest.bodies.actors["actor_id"]) == 0
    torch = next(i for i in _items(sim) if i["pos_mm"][0] == SPAWN[0])
    assert (torch["holder"], torch["pos_mm"]) == (0, list(SPAWN))
    assert _codes(_step(sim, Leave(apply_tick=sim.tick, actor_id=1))) == [RefusalCode.NO_BODY]


def test_a_leave_ends_its_pilot_with_an_event_naming_the_kindle():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Kindle(WALL_POINT, 300), seq=2).success
    assert len(sim.frames.latest.bodies.pilots["actor_id"]) == 1
    _step(sim, Leave(apply_tick=sim.tick, actor_id=1))
    assert Event("pilot_ended", 1, (1, 2)) in _events(sim)
    assert len(sim.frames.latest.bodies.pilots["actor_id"]) == 0
    assert dict(world_of(sim).sources) == {}  # Executor delta S4: its 500 kW sphere goes with it


# -- reach from the shoulders (O194 R4, R5; bodies.md §3.2) ------------------------------------------------------------


def test_a_floor_point_beside_the_feet_is_out_of_reach_standing_and_in_reach_crouched():
    sim = _world(holding=None, items=[_at(SPAWN[0] + 300), _at(SPAWN[0] + 450, kind="extinguisher")])
    _joined(sim)
    near = (SPAWN[0] + 300, SPAWN[1], FLOOR_Z)
    before = _items(sim)
    standing = _one(sim, acts.Grab(near), seq=1)
    assert (standing.code, standing.field) == (RefusalCode.OUT_OF_REACH, "point_mm")
    assert _items(sim) == before
    assert _one(sim, acts.Posture("crouch"), seq=2).success
    assert _one(sim, acts.Grab(near), seq=3).success  # 0.3 m ahead: inside the crouched sphere's 0.425 m
    assert _actor(sim, 1)["held"] != 0


def test_past_the_crouched_reach_a_floor_point_is_out_of_reach_and_a_held_item_does_not_lengthen_it():
    sim = _world(items=[_at(SPAWN[0] + 450, kind="extinguisher")])  # holding a torch (R5)
    _joined(sim)
    assert _one(sim, acts.Posture("crouch"), seq=1).success
    far = (SPAWN[0] + 450, SPAWN[1], FLOOR_Z)  # 0.45 m ahead: past the crouched floor edge, about 0.425 m
    assert _one(sim, acts.Drop(far), seq=2).code is RefusalCode.OUT_OF_REACH
    assert _one(sim, acts.Drop((SPAWN[0] + 300, SPAWN[1], FLOOR_Z + 100)), seq=3).success
    assert _one(sim, acts.Grab(far), seq=4).code is RefusalCode.OUT_OF_REACH


# -- grab and drop (bodies.md §5.2) ------------------------------------------------------------------------------------


def test_grab_refuses_full_hands_then_reach_then_a_point_with_no_item():
    sim = _world(items=[_at(SPAWN[0] + 300, kind="extinguisher")])
    _joined(sim)
    assert _one(sim, acts.Grab((SPAWN[0] + 300, SPAWN[1], FLOOR_Z)), seq=1).code is RefusalCode.HANDS_FULL
    assert _one(sim, acts.Drop((SPAWN[0] - 200, SPAWN[1], 900)), seq=2).success
    assert _one(sim, acts.Grab((5000, 2000, FLOOR_Z)), seq=3).code is RefusalCode.OUT_OF_REACH
    assert _one(sim, acts.Grab((SPAWN[0], SPAWN[1] + 300, 1200)), seq=4).code is RefusalCode.NO_ITEM


def test_a_grab_then_a_drop_in_one_tick_both_apply():
    sim = _world(holding=None, items=[_at(SPAWN[0] + 300)])
    _joined(sim)
    _one(sim, acts.Posture("crouch"), seq=1)
    report = _step(
        sim,
        act(acts.Grab((SPAWN[0] + 300, SPAWN[1], FLOOR_Z)), tick=sim.tick, seq=2),
        act(acts.Drop((SPAWN[0] + 200, SPAWN[1] - 200, FLOOR_Z + 100)), tick=sim.tick, seq=3),
    )
    assert _codes(report) == [None, None]
    assert _actor(sim, 1)["held"] == 0


def test_two_grabs_of_one_item_in_one_tick_give_it_to_the_lower_key_and_the_second_finds_no_item():
    sim = _world(holding=None, items=[_at(950)])
    _joined(sim)
    _walked(sim, (1300, 2000), seq=1)
    _joined(sim, 2, key="runner_b")
    _step(sim, *(act(acts.Posture("crouch"), tick=sim.tick, seq=2, actor=a) for a in (1, 2)))
    point = (950, 2000, FLOOR_Z)
    report = _step(sim, *(act(acts.Grab(point), tick=sim.tick, seq=3, actor=a) for a in (1, 2)))
    assert _codes(report) == [None, RefusalCode.NO_ITEM]
    assert (_actor(sim, 1)["held"] != 0, _actor(sim, 2)["held"]) == (True, 0)


def test_drop_refuses_empty_hands_then_reach_then_a_solid_point():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Drop((5000, 2000, 900)), seq=1).code is RefusalCode.OUT_OF_REACH
    assert _one(sim, acts.Posture("crouch"), seq=2).success
    in_the_floor = (SPAWN[0], SPAWN[1], FLOOR_Z - 100)
    assert _one(sim, acts.Drop(in_the_floor), seq=3).code is RefusalCode.SPACE_TAKEN
    assert _one(sim, acts.Drop((SPAWN[0] + 200, SPAWN[1], FLOOR_Z + 100)), seq=4).success
    assert _one(sim, acts.Drop((SPAWN[0] + 200, SPAWN[1], FLOOR_Z + 100)), seq=5).code is RefusalCode.EMPTY_HANDED


def test_a_dropped_item_rests_within_one_cell_of_its_support():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Drop((SPAWN[0] + 200, SPAWN[1], 900)), seq=1).success  # half a metre above the floor
    sim.step([])
    torch = next(i for i in _items(sim) if i["holder"] == 0 and i["pos_mm"][0] == SPAWN[0] + 200)
    assert FLOOR_Z <= torch["pos_mm"][2] < FLOOR_Z + 200  # one cell at 0.2 m


# -- postures and gaze (bodies.md §3.2, §3.3) --------------------------------------------------------------------------


def test_a_posture_the_archetype_lacks_is_out_of_range_and_standing_under_a_ceiling_is_space_taken():
    sim = _world()
    _joined(sim)
    refused = _one(sim, acts.Posture("prone"), seq=1)
    assert (refused.code, refused.field) == (RefusalCode.OUT_OF_RANGE, "name")
    assert _one(sim, acts.Posture("crouch"), seq=2).success
    # Over the crouched head (1.6 m) and under the standing one (2.2 m): from 1.8 m, two coarse cells thick. The 0.6 m
    # between the heads leaves no underside more than one coarse cell from both on the 0.2 m grid (Physics F9).
    roof = Imagine("roof", (0.3, 1.7, 1.8), (Box((0.0, 0.0, 0.0), (0.6, 0.6, 0.4), "wood"),))
    assert _step(sim, record(roof, "roof", tick=sim.tick, seq=1, actor=9)).outcomes[0].success
    assert _one(sim, acts.Posture("stand"), seq=3).code is RefusalCode.SPACE_TAKEN
    assert _actor(sim, 1)["posture"] == 2


def test_a_gaze_past_the_archetype_s_range_is_refused_never_clamped():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Gaze(1570, -870), seq=1).success  # the human's ends
    assert _actor(sim, 1)["gaze"] == [1570, -870]
    for seq, (yaw, pitch) in enumerate([(1571, 0), (0, 791), (0, -871), (-1571, 0)], start=2):
        assert _one(sim, acts.Gaze(yaw, pitch), seq=seq).code is RefusalCode.OUT_OF_RANGE
    assert _actor(sim, 1)["gaze"] == [1570, -870]
    assert _one(sim, acts.Gaze(4000, 0), seq=9).code is RefusalCode.OUT_OF_RANGE  # past the world's ceiling: stage 1


def test_regulate_is_refused_no_regulation_for_a_body_and_no_body_without_one():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Regulate("warmth", "shiver", 1), seq=1).code is RefusalCode.NO_REGULATION
    assert _one(sim, acts.Regulate("warmth", "shiver", 1), seq=1, actor=2).code is RefusalCode.NO_BODY


# -- held acts (bodies.md §5.3; O221 R6) -------------------------------------------------------------------------------


def test_kindle_refuses_in_its_order_and_lights_one_pilot_until_it_ends():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=1).code is RefusalCode.OUT_OF_REACH
    _walked(sim, (1500, 900), seq=2)
    lit = _one(sim, acts.Kindle(WALL_POINT, 30), seq=3)
    assert (lit.success, lit.region) == (True, "wall_south")
    (end,) = sim.frames.latest.bodies.pilots["end_tick"].tolist()
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=4).code is RefusalCode.PILOT_LIVE
    while sim.tick <= end:
        sim.step([])
    assert Event("pilot_ended", 1, (1, 3)) in _events(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=5).code is RefusalCode.RESTRIKE_WAIT


def test_a_held_act_needs_an_item_offering_it_and_douse_spends_the_charge_until_it_is_spent():
    sim = _world(holding="extinguisher")
    _joined(sim)
    assert _one(sim, acts.Kindle(WALL_POINT, 30), seq=1).code is RefusalCode.NO_IGNITER
    point = (SPAWN[0] + 300, SPAWN[1], 1000)
    for seq in range(2, 12):  # ten acts of 200 g each empty 2,000 g
        assert _one(sim, acts.Douse(point), seq=seq).success
    (charge,) = [i["charge"] for i in _items(sim) if i["holder"] == 1]
    assert charge == 0
    assert _one(sim, acts.Douse(point), seq=12).code is RefusalCode.ITEM_SPENT
    assert _one(sim, acts.Drop((SPAWN[0] + 200, SPAWN[1], 900)), seq=13).success
    assert _one(sim, acts.Douse(point), seq=14).code is RefusalCode.EMPTY_HANDED
    torch = _world()
    _joined(torch)
    assert _one(torch, acts.Douse(point), seq=1).code is RefusalCode.ACT_NOT_OFFERED


def test_a_douse_takes_a_source_out_to_its_radius_plus_50_mm_and_needs_reach():
    # Executor delta N-A: the margin and the reach check were unguarded.
    sim = _world(holding="extinguisher")
    _joined(sim)
    x, y, z = SPAWN[0] + 300, SPAWN[1], 1000
    t = sim._body.start(sim.tick, tick_us=sim.config.tick_us, grid=world_of(sim).grid, binds=False)
    edge = HeatSource(((x + 150) / 1000, y / 1000, z / 1000), 0.1, 1.0)  # exactly radius + 50 mm away
    past = HeatSource(((x - 151) / 1000, y / 1000, z / 1000), 0.1, 1.0)
    sources = {"edge": edge, "past": past}
    held.douse(t, (1, 9), acts.Douse((x, y, z)), sources=sources)
    assert sources == {"past": past}
    with pytest.raises(ActionRefused) as caught:
        held.douse(t, (1, 10), acts.Douse((x + 3000, y, z)), sources={})
    assert caught.value.code is RefusalCode.OUT_OF_REACH


# -- motion (tile §2.3) ------------------------------------------------------------------------------------------------


def test_a_held_direction_walks_every_tick_until_it_is_dropped_and_faces_its_way():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Move((1, 0)), seq=1).success
    xs = [_actor(sim, 1)["pos_mm"][0]]
    for _ in range(3):
        sim.step([])
        xs.append(_actor(sim, 1)["pos_mm"][0])
    assert xs[0] > SPAWN[0]
    assert all(b > a for a, b in itertools.pairwise(xs))
    assert _actor(sim, 1)["facing"] == [1000, 0]
    assert _one(sim, acts.Move(None), seq=2).success
    stopped = _actor(sim, 1)["pos_mm"]
    _quiet(sim, 2)
    assert _actor(sim, 1)["pos_mm"] == stopped


def test_a_crouch_and_a_step_in_one_tick_step_crouched():
    paces = {}
    for posture in ("stand", "crouch"):
        sim = _world()
        _joined(sim)
        _step(sim, act(acts.Posture(posture), tick=sim.tick, seq=1), act(acts.Move((1, 0)), tick=sim.tick, seq=2))
        paces[posture] = _actor(sim, 1)["pos_mm"][0] - SPAWN[0]
    assert 0 < paces["crouch"] < paces["stand"]  # 0.7 m/s against 1.4 m/s


def test_a_walk_slides_along_a_wall_instead_of_stopping():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Move((1000, -1000)), seq=2).success  # into wall_south at 45 degrees
    start_x = _actor(sim, 1)["pos_mm"][0]
    _quiet(sim, 4)
    x, y, _ = _actor(sim, 1)["pos_mm"]
    assert x > start_x  # it keeps its east component
    assert y >= 650  # the wall's face is at 400 mm, the body's radius 250


def test_a_move_to_names_its_arrival_with_the_intent_that_caused_it():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=7)
    assert Event("arrived", 1, (1, 7)) in _events(sim)
    body = _actor(sim, 1)
    assert abs(body["pos_mm"][0] - 1500) <= 100  # its walk node, within a cell
    assert abs(body["pos_mm"][1] - 900) <= 100


def test_a_move_to_inside_a_solid_or_outside_the_world_is_refused():
    sim = _world()
    _joined(sim)
    inside = _one(sim, acts.MoveTo((6300, 2900)), seq=1)  # the crate
    outside = _one(sim, acts.MoveTo((20000, 2000)), seq=2)
    assert {inside.code, outside.code} <= {RefusalCode.UNREACHABLE, RefusalCode.NO_PATH}
    assert _actor(sim, 1)["motion"] == 0


# -- state: the checkpoint and the digest (bodies.md §2) ---------------------------------------------------------------


def test_a_checkpoint_mid_walk_restores_to_the_live_run_s_next_ticks():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo((3000, 2000)), seq=1).success
    _quiet(sim, 2)
    assert _actor(sim, 1)["motion"] != 0  # still walking
    restored = Simulation.restore(sim.checkpoint(), documents=sim_documents(sim), tables={})
    live = [sim.step([]).digest for _ in range(6)]
    again = [restored.step([]).digest for _ in range(6)]
    assert live == again


def sim_documents(sim: Simulation) -> Any:
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    scene["spawns"][0]["holding"] = "torch"
    return dataclasses.replace(docs, scene=scene)


def test_a_body_field_changed_through_the_window_changes_the_digest():
    one, two = _world(), _world()
    for sim in (one, two):
        _joined(sim)
    a = _step(one, act(acts.Gaze(100, 0), tick=one.tick, seq=1))
    b = _step(two, act(acts.Gaze(101, 0), tick=two.tick, seq=1))
    assert a.digest != b.digest
    assert one.step([]).digest != two.step([]).digest  # the state member, not only the tick's records


def test_a_strike_leaves_bodies_and_items_unchanged():
    sim = _world()
    _joined(sim)
    before = (_actor(sim, 1), _items(sim))
    _step(sim, record(Strike(5.0e5, 0.2, None), "crate", tick=sim.tick, seq=1, actor=9))
    assert (_actor(sim, 1), _items(sim)) == before


def test_a_join_line_carries_its_instance_into_the_body():
    sim = _world()
    _joined(sim)
    assert sim.frames.latest.bodies.appearance["skin_lab"].tolist() == [list(INSTANCE.skin_lab)]
    assert isinstance(join(1, tick=1, key="k"), Join)


# -- the rest of each path (5b PR 2's gate: every branch of the body's stage 2 and motion) ----------------------------


def _torch_world(**torch: float) -> Simulation:
    """The alley with its torch's kindle values changed: ``power_w=6e5`` puts it past the world's ceiling."""
    docs = documents()
    types: Any = copy.deepcopy(dict(docs.item_types))
    types["torch"]["acts"][0].update(torch)
    return start(dataclasses.replace(docs, item_types=types))


def test_kindle_refuses_past_the_item_s_maximum_past_the_world_s_ceiling_and_off_any_surface():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Kindle(WALL_POINT, 601), seq=2).code is RefusalCode.OVER_ITEM_MAX  # the torch's 60 s
    assert _one(sim, acts.Kindle((1500, 900, 1400), 30), seq=3).code is RefusalCode.NOT_ON_SURFACE  # in the air
    hot = _torch_world(power_w=6.0e5)
    _joined(hot)
    _walked(hot, (1500, 900), seq=1)
    assert _one(hot, acts.Kindle(WALL_POINT, 30), seq=2).code is RefusalCode.OUT_OF_RANGE  # the item past 500 kW


def test_a_kindle_where_two_surfaces_meet_is_ambiguous():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 700), seq=1)
    _one(sim, acts.Posture("crouch"), seq=2)
    corner = (1500, 400, FLOOR_Z)  # the floor's top and wall_south's north face
    assert _one(sim, acts.Kindle(corner, 30), seq=3).code is RefusalCode.AMBIGUOUS_POINT


def test_a_pilot_that_would_end_past_the_wire_s_last_tick_is_refused():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    t = sim._body.start(2**32 - 100, tick_us=sim.config.tick_us, grid=world_of(sim).grid, binds=False)
    with pytest.raises(ActionRefused) as caught:
        held.kindle(
            t,
            (1, 9),
            acts.Kindle(WALL_POINT, 300),
            limits=world_of(sim).limits,
            sources={},
            fuel=world_of(sim).fuel.tables,
        )
    assert (caught.value.code, caught.value.field) == (RefusalCode.OUT_OF_RANGE, "duration_ticks")


def test_a_douse_away_from_a_pilot_leaves_it_burning():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Kindle(WALL_POINT, 300), seq=2).success
    _walked(sim, (2600, 1300), seq=3)
    _one(sim, acts.Posture("crouch"), seq=4)
    assert _one(sim, acts.Drop((2700, 1500, 600)), seq=5).success
    assert _one(sim, acts.Grab((3000, 1200, 470)), seq=6).success
    assert _one(sim, acts.Douse((2800, 1300, 700)), seq=7).success  # 1.4 m from the pilot
    assert sim.frames.latest.bodies.pilots["actor_id"].tolist() == [1]


def test_two_items_at_one_point_make_a_grab_ambiguous():
    sim = _world(holding=None, items=[_at(SPAWN[0] + 300), _at(SPAWN[0] + 300, kind="extinguisher")])
    _joined(sim)
    _one(sim, acts.Posture("crouch"), seq=1)
    assert _one(sim, acts.Grab((SPAWN[0] + 300, SPAWN[1], FLOOR_Z)), seq=2).code is RefusalCode.AMBIGUOUS_POINT


def test_an_empty_handed_leave_drops_nothing_and_a_null_move_while_idle_changes_nothing():
    sim = _world(holding=None)
    _joined(sim)
    before = _actor(sim, 1)
    assert _one(sim, acts.Move(None), seq=1).success
    assert _actor(sim, 1) == before
    items = _items(sim)
    assert _codes(_step(sim, Leave(apply_tick=sim.tick, actor_id=1))) == [None]
    assert _items(sim) == items


def test_a_move_to_where_the_body_stands_arrives_at_once():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo(SPAWN[:2]), seq=1).success
    assert Event("arrived", 1, (1, 1)) in _events(sim)
    assert _actor(sim, 1)["motion"] == 0


def test_a_target_inside_a_solid_is_unreachable_and_one_walled_off_has_no_path():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo((6300, 2900)), seq=1).code is RefusalCode.UNREACHABLE  # the crate's middle
    _walled(sim, 1)
    assert _one(sim, acts.MoveTo((3000, 2000)), seq=2).code is RefusalCode.NO_PATH


def test_a_target_the_body_cannot_stand_on_walks_to_the_nearest_free_node():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.MoveTo((1500, 500)), seq=2).success  # 100 mm off the alley's wall, inside the radius
    _quiet(sim, 30)
    x, y, _ = _actor(sim, 1)["pos_mm"]
    assert _actor(sim, 1)["motion"] == 0
    assert abs(x - 1500) <= 300
    assert 650 <= y <= 800


# The alley's width in two halves (an imagined object is at most 3 m across), at x = 2.4 m.
_WALLS = tuple(
    Imagine(f"wall_{n}", (2.4, y, 0.4), (Box((0.0, 0.0, 0.0), (0.2, 1.6, 0.4), "wood"),))
    for n, y in (("a", 0.4), ("b", 2.0))
)


def _walled(sim: Simulation, seq: int) -> None:
    report = _step(sim, *(record(w, w.name, tick=sim.tick, seq=seq + n, actor=9) for n, w in enumerate(_WALLS)))
    assert all(o.success for o in report.outcomes)


_POST = Imagine("post", (1.6, 1.8, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))  # on the straight line


def test_a_path_blocked_once_is_replanned_and_a_second_block_ends_it():
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo((3000, 2000)), seq=1).success
    first = _actor(sim, 1)["path_version"]
    _step(sim, record(_POST, "post", tick=sim.tick, seq=1, actor=9))
    for _ in range(8):
        sim.step([])
    body = _actor(sim, 1)
    assert body["path_version"] == first + 1  # replanned round the post, still walking
    assert body["motion"] == 2
    _walled(sim, 2)
    for _ in range(12):
        sim.step([])
        if any(e.kind == "path_blocked" for e in _events(sim)):
            break
    assert Event("path_blocked", 1, (1, 1)) in _events(sim)
    assert _actor(sim, 1)["motion"] == 0


def test_a_held_direction_into_a_wall_stops_against_it():
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Move((0, -1)), seq=2).success
    _quiet(sim, 4)
    against = _actor(sim, 1)["pos_mm"]
    sim.step([])
    assert _actor(sim, 1)["pos_mm"] == against
    assert 650 <= against[1] < 650 + 140  # a whole step or none: within one stride of the face (400 + 250 mm)


def test_a_held_motion_without_a_direction_is_a_programming_error():
    sim = _world()
    _joined(sim)
    t = sim._body.start(sim.tick, tick_us=sim.config.tick_us, grid=world_of(sim).grid, binds=False)
    body = dataclasses.replace(t.bodies.rows[1], motion=HELD, held_dir=None)
    with pytest.raises(ValueError, match="holds no direction"):
        motion._hold(t, body)


def test_a_restore_refuses_a_checkpoint_whose_bodies_are_not_a_body_snapshot():
    sim = _world()
    _joined(sim)
    with pytest.raises(TypeError, match="BodySnapshot"):
        Simulation.restore(dataclasses.replace(sim.checkpoint(), bodies=None), tables={})


def test_a_region_that_is_no_longer_solid_is_no_kindle_target():
    sim = _world()
    regions = dict(world_of(sim).grid.regions)
    on_floor = (5000, 2000, FLOOR_Z)
    assert target(regions, on_floor, object_only=()) == ["floor"]
    regions["floor"] = dataclasses.replace(regions["floor"], solid=False)
    assert target(regions, on_floor, object_only=()) == []


@pytest.mark.parametrize(
    ("holding", "items", "what"),
    [("phaser", None, "spawn runner's holding"), ("torch", [_at(1500, kind="phaser")], "a scene item's type")],
)
def test_a_world_whose_spawn_or_item_names_an_unknown_type_is_refused(
    holding: str, items: list[dict[str, Any]] | None, what: str
):
    with pytest.raises(Refused, match=f"{what} 'phaser' is not an item type") as refused:
        _world(holding=holding, items=items)
    assert refused.value.code is RefusalCode.UNKNOWN_KIND


def test_a_join_whose_body_key_a_live_body_holds_is_refused_until_that_body_leaves():
    # O224 R9 (Trust N2): two live bodies under one key would make lifecycle lines and creators name both.
    sim = _world()
    _joined(sim)
    report = _step(sim, join(2, tick=sim.tick, key="runner_a"))
    assert _codes(report) == [RefusalCode.DUPLICATE_ID]
    assert report.outcomes[0].field == "body_key"
    assert sim.last_actor_id == 2  # past the id's check, a refused join still spends its id
    _step(sim, Leave(apply_tick=sim.tick, actor_id=1))
    _joined(sim, 3, key="runner_a")  # the key is free once its body has left


def test_a_failed_agent_s_body_halts_and_its_acts_are_refused_until_it_readies():
    # O224 R2 (Bio-faithful SF-2): a held move carried a failed agent's body 700 mm in 5 ticks.
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.Move((1, 0)), seq=1).success
    _quiet(sim, 2)
    _step(sim, AgentFailed(apply_tick=sim.tick, actor_id=1, npc="runner_a", reason="crashed"))
    stopped = _actor(sim, 1)["pos_mm"]
    _quiet(sim, 5)
    assert _actor(sim, 1)["pos_mm"] == stopped
    assert _actor(sim, 1)["motion"] == 0
    assert _one(sim, acts.Gaze(0, 0), seq=2).code is RefusalCode.AGENT_DOWN
    _step(sim, AgentReady(apply_tick=sim.tick, actor_id=1, npc="runner_a"))
    assert _one(sim, acts.Gaze(0, 0), seq=3).success


def test_a_failed_agent_s_strike_and_imagine_are_refused_too_and_a_host_s_are_not():
    # Bio delta SF-A: R2 refused only body acts; a logged strike from the failed actor applied.
    sim = _world()
    _joined(sim)
    _step(sim, AgentFailed(apply_tick=sim.tick, actor_id=1, npc="runner_a", reason="crashed"))
    strike = record(Strike(5.0e5, 0.2, None), "crate", tick=sim.tick, seq=1, actor=1)
    shed = record(Imagine("shed", (4.0, 1.0, 0.4), (Box((0, 0, 0), (0.4, 0.4, 0.4), "wood"),)), "shed", tick=sim.tick,
                  seq=2, actor=1)  # fmt: skip
    host = record(Strike(5.0e5, 0.2, None), "crate", tick=sim.tick, seq=1, actor=9)
    report = _step(sim, strike, shed, host)
    assert [(o.intent, o.code, o.field) for o in report.outcomes] == [
        ((1, 1), RefusalCode.AGENT_DOWN, None),
        ((1, 2), RefusalCode.AGENT_DOWN, None),
        ((9, 1), None, None),
    ]


def test_an_agent_that_fails_mid_path_stops_where_it_is_with_no_path():
    # Executor delta S-A: only a held direction was shown to halt; a path's waypoints were unguarded.
    sim = _world()
    _joined(sim)
    assert _one(sim, acts.MoveTo((3000, 2000)), seq=1).success
    _quiet(sim, 2)
    _step(sim, AgentFailed(apply_tick=sim.tick, actor_id=1, npc="runner_a", reason="crashed"))
    stopped = _actor(sim, 1)
    _quiet(sim, 5)
    assert (_actor(sim, 1)["pos_mm"], stopped["motion"], stopped["path_state"]) == (stopped["pos_mm"], 0, NO_PATH)
    assert sim._body.bodies.rows[1].waypoints == ()  # the store's own row, read directly
    assert sim._body.bodies.rows[1].cause is None  # no intent drives a halted body (Bio-faithful delta NIT A)


def test_a_lifecycle_line_naming_another_body_is_refused_and_changes_nothing():
    # Trust delta N4(b): after R2 an agent_ready whose npc was another body's key cleared the failure.
    sim = _world()
    _joined(sim)
    _step(sim, AgentFailed(apply_tick=sim.tick, actor_id=1, npc="runner_a", reason="crashed"))
    report = _step(sim, AgentReady(apply_tick=sim.tick, actor_id=1, npc="runner_b"))
    assert [(o.code, o.field) for o in report.outcomes] == [(RefusalCode.WRONG_TARGET, "npc")]
    assert _one(sim, acts.Gaze(0, 0), seq=1).code is RefusalCode.AGENT_DOWN


def test_a_lifecycle_line_for_an_actor_with_no_body_changes_nothing():
    sim = _world()
    before = sim.frames.latest.bodies
    report = _step(sim, AgentFailed(apply_tick=sim.tick, actor_id=7, npc="nobody", reason="hung"))
    assert _codes(report) == [None]
    after = sim.frames.latest.bodies
    assert all(np.array_equal(after.actors[c], before.actors[c]) for c in before.actors)


def test_a_douse_that_puts_out_a_pilot_ends_it_with_the_douse_as_its_cause():
    # O224 R3 and R5: the douse ends the pilot, takes its source, and the event names the douse, not the kindle.
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Kindle(WALL_POINT, 300), seq=2).success
    assert list(world_of(sim).sources) == ["pilot:1"]
    _walked(sim, (2600, 1300), seq=3)
    _one(sim, acts.Posture("crouch"), seq=4)
    assert _one(sim, acts.Drop((2700, 1500, 600)), seq=5).success
    assert _one(sim, acts.Grab((3000, 1200, 470)), seq=6).success
    _one(sim, acts.Posture("stand"), seq=7)
    _walked(sim, (1500, 900), seq=8)
    assert _one(sim, acts.Douse(WALL_POINT), seq=9).success
    assert Event("pilot_ended", 1, (1, 9)) in _events(sim)
    assert sim.frames.latest.bodies.pilots["actor_id"].tolist() == []
    assert dict(world_of(sim).sources) == {}


def test_another_actor_s_douse_ends_a_pilot_with_its_own_intent_as_the_cause():
    # Bio delta SF-B: with one actor, a cause naming the pilot's owner and the douse's seq passed for the douser's.
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    assert _one(sim, acts.Kindle(WALL_POINT, 300), seq=2).success
    _joined(sim, 2, key="runner_b")
    _walked(sim, (2600, 1300), seq=1, actor=2)
    _one(sim, acts.Posture("crouch"), seq=2, actor=2)
    assert _one(sim, acts.Drop((2700, 1500, 600)), seq=3, actor=2).success
    assert _one(sim, acts.Grab((3000, 1200, 470)), seq=4, actor=2).success
    _one(sim, acts.Posture("stand"), seq=5, actor=2)
    _walked(sim, (1500, 1000), seq=6, actor=2)
    assert _one(sim, acts.Douse(WALL_POINT), seq=7, actor=2).success
    assert [e for e in _events(sim) if e.kind == "pilot_ended"] == [Event("pilot_ended", 1, (2, 7))]
    assert dict(world_of(sim).sources) == {}


def test_a_second_actor_cannot_kindle_a_region_another_pilot_burns():
    # O224 R6 (Physics F3): two pilots on one point put 1 MW there, twice the 500 kW ceiling.
    sim = _world()
    _joined(sim)
    _joined(sim, 2, key="runner_b")
    _walked(sim, (1500, 900), seq=1)
    _walked(sim, (1500, 900), seq=1, actor=2)
    assert _one(sim, acts.Kindle(WALL_POINT, 300), seq=2).success
    refused = _one(sim, acts.Kindle((1700, 400, 1200), 300), seq=2, actor=2)
    assert (refused.code, refused.field) == (RefusalCode.PILOT_LIVE, "point_mm")
    assert list(world_of(sim).sources) == ["pilot:1"]


def _padded(pad_m: tuple[float, float] = (0.4, 0.8)) -> Simulation:
    """The alley with a wooden strip in the floor across the spawn, ``pad_m`` in x, so a strike can open a crater, and
    no resting item: only the bodies wake the motion step when the world moves (Executor delta S-B)."""
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    scene["items"] = []
    low, high = pad_m
    scene["primitives"][0]["min_m"] = [high, 0.0, 0.0]
    pad = {"kind": "box", "name": "pad", "material": "wood", "min_m": [low, 0.0, 0.0], "max_m": [high, 4.0, 0.4]}
    under = [
        {"kind": "box", "name": "floor_w", "material": "concrete", "min_m": [0.0, 0.0, 0.0], "max_m": [low, 4.0, 0.4]}
    ]
    scene["primitives"][1:1] = [*(under if low > 0 else []), pad]
    return start(dataclasses.replace(docs, scene=scene))


def test_a_crater_narrower_than_the_body_leaves_it_standing_on_the_rim_and_free_to_walk():
    # O237 R1 (Physics delta N1): resting at its centre sank it into the pit, where every later act was refused.
    sim = _padded()
    _joined(sim)
    _step(sim, record(Strike(2.0e6, 0.2, None), "pad", tick=sim.tick, seq=1, actor=9))
    sim.step([])  # the crater opened in the strike's tick; the next motion step rests the body
    assert _actor(sim, 1)["pos_mm"] == list(SPAWN)
    assert _one(sim, acts.Posture("crouch"), seq=2).success
    assert _one(sim, acts.MoveTo((3000, 2000)), seq=3).success


def test_a_crater_wider_than_the_body_drops_it_unharmed_into_open_space():
    # O224 R10, O237 R1 (Physics F5): its foot height never changed, so it stood on air over a crater.
    sim = _padded((0.0, 1.2))
    _joined(sim)
    _step(sim, record(Strike(1.0e7, 0.2, None), "pad", tick=sim.tick, seq=1, actor=9))
    sim.step([])
    x, y, z = _actor(sim, 1)["pos_mm"]
    assert ((x, y), z < FLOOR_Z) == (SPAWN[:2], True)
    assert _one(sim, acts.Posture("crouch"), seq=2).success  # not inside a solid: the posture's predicate passes


def test_a_body_alone_makes_a_tick_run_when_the_world_moved_since_it_last_rested():
    # O224 R10: with no resting item, a moved topology must still wake the motion step for the bodies.
    sim = _world(holding="torch", items=[])
    _joined(sim)
    state = sim._body  # BodyState's own rule, read directly
    rested = state.items.rested_version
    assert not [i for i in state.items.rows.values() if i.holder == 0]
    assert state.busy(sim.tick, rested + 1)
    assert not state.busy(sim.tick, rested)


@pytest.mark.parametrize(
    ("edit", "what"),
    [
        (lambda scene: scene["spawns"][0].update(at_m=[5.0, 0.2, 0.4]), "spawn runner has no room"),  # in wall_south
        (lambda scene: scene["items"].append(_at(600, z_mm=300)), "placed inside floor"),
        (lambda scene: scene["spawns"][0].update(archetype="humna", at_m=[5.0, 0.2, 0.4]), "names no archetype"),
    ],
)
def test_a_spawn_or_scene_item_inside_a_solid_is_refused_when_the_world_is_built(edit, what):
    # Trust S1 and S2: the spawn built silently and refused every join; the item rested at 200 or 300 mm by grid.
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    edit(scene)
    with pytest.raises(Refused, match=what) as refused:
        start(dataclasses.replace(docs, scene=scene))
    assert refused.value.code is (RefusalCode.DANGLING_REFERENCE if "archetype" in what else RefusalCode.SPACE_TAKEN)


_SCENE_BLOCK = {
    "kind": "box",
    "name": "block",
    "material": "concrete",
    "min_m": [4.0, 1.0, 0.4],
    "max_m": [4.9, 2.0, 0.9],
}
_SCENE_POST = {"kind": "cylinder", "name": "post", "material": "wood", "center_xy_m": [8.0, 2.0], "radius_m": 0.3,
         "z_m": [0.4, 1.4]}  # fmt: skip
_SCENE_DOOR = {"kind": "box", "material": "air", "min_m": [4.2, 1.2, 0.4], "max_m": [4.6, 1.8, 0.9]}


def test_a_world_with_no_body_documents_builds_its_spawns_and_refuses_every_join():
    # Executor delta 2 N-3: the exemption had no test. With no archetypes nothing can resolve a spawn's archetype, so
    # construction doesn't refuse it; a join finds no spawn for any archetype.
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    scene["items"] = []
    for spawn in scene["spawns"]:
        spawn.pop("holding", None)
    sim = Simulation.from_documents(
        dataclasses.replace(docs, scene=scene, archetypes={}), dx_m=0.2, config=T3, needs=no_needs(T3)
    )
    (joined,) = _step(sim, join(1, tick=sim.tick, key="runner_a")).outcomes
    assert joined.code is RefusalCode.NO_SPAWN


@pytest.mark.parametrize(
    ("at_mm", "extra", "inside"),
    [
        ((4500, 1500, 850), [], True),  # Trust delta S2: accepted at 0.2 m, resting 800 mm inside the block
        ((4850, 1500, 600), [], True),  # Trust delta S2: accepted at 0.2 m, falling through the block to the floor
        ((4500, 1500, 900), [], False),  # on the block's top face: open space, as the mask's half-open bound says
        ((4500, 1500, 600), [_SCENE_DOOR], False),  # in a doorway air carves into the block
        ((8100, 2100, 1000), [_SCENE_POST], True),  # inside an authored cylinder
        ((8250, 2250, 1000), [_SCENE_POST], False),  # in its bounding box, outside its radius
    ],
)
def test_a_scene_item_is_judged_on_the_authored_shapes_so_every_grid_agrees(dx_m, at_mm, extra, inside):
    # O237 R2: the cell check refused these at 0.1 and 0.05 m and accepted them at 0.2 m.
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    scene["primitives"] += [_SCENE_BLOCK, *extra]
    scene["items"].append(_at(at_mm[0], at_mm[1], at_mm[2]))
    built = dataclasses.replace(docs, scene=scene)
    if not inside:
        Simulation.from_documents(built, dx_m=dx_m, config=T3, needs=no_needs(T3))
        return
    with pytest.raises(Refused, match=r"placed inside (block|post)") as refused:
        Simulation.from_documents(built, dx_m=dx_m, config=T3, needs=no_needs(T3))
    assert (refused.value.code, refused.value.field) == (RefusalCode.SPACE_TAKEN, "items")


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `fires-can-stand-past-the-measured-500-kw` (docs/known_gaps.md): one wall holds an unlogged "
    "host's 500 kW v0 `ignite` and a 500 kW pilot at once, 1.0 MW (2026-12-19, Physics F3). 6.1b's pilot sets no "
    "sphere source (torch_pilot.md §2), so this gate then flips.",
)
def test_no_wall_holds_fires_past_the_measured_500_kw():
    sim = _world()
    _joined(sim)
    lit = _step(sim, record(Ignite(500_000.0, 0.3), "wall_south", tick=sim.tick, seq=1, actor=9)).outcomes[0]
    try:
        _walked(sim, (1500, 900), seq=2)
    except AssertionError as e:  # a precondition, so it can't pass for the gap
        raise RuntimeError("the body never reached the wall") from e
    kindled = _one(sim, acts.Kindle(WALL_POINT, 300), seq=3)
    if not (lit.success and kindled.success):
        raise RuntimeError(f"the scenario's acts didn't apply: {lit}, {kindled}")
    assert sum(s.power_w for s in world_of(sim).sources.values()) <= 500_000.0


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `a-body-reaches-through-a-wall` (docs/known_gaps.md): reach is a distance from a shoulder with "
    "no test of what lies between (bodies.md §3.2), so a body kindles a wall's far face through 0.4 m of concrete "
    "(Physics F4, Bio-faithful SF-3). Step 8 (phase1/tile) adds a line-of-reach check before its exit script (O237 "
    "R3); this gate then flips.",
)
def test_a_body_cannot_kindle_a_wall_s_far_face_through_the_wall():
    sim = _world()
    _joined(sim)
    try:
        _walked(sim, (1500, 700), seq=1)
    except AssertionError as e:  # a precondition, so it can't pass for the gap
        raise RuntimeError("the body never reached the wall") from e
    far_face = (1500, 0, 1000)  # wall_south's outer face, 0.4 m of concrete from the body's side
    assert _one(sim, acts.Kindle(far_face, 30), seq=2).code is RefusalCode.OUT_OF_REACH


def test_a_solid_may_be_imagined_where_a_held_item_was_last_let_go():
    # O262: a held item goes with its body, so only a resting item refuses the cells under its point. The spawn's
    # torch keeps (600, 2000, 400) mm as its point while held; once its body has walked off, a box there is accepted.
    sim = _world()
    _joined(sim)
    _walked(sim, (1500, 900), seq=1)
    (torch,) = [i for i in sim._body.items.rows.values() if i.holder == 1]
    assert torch.pos_mm == (600, 2000, 400)
    box = Imagine("box", (0.4, 1.8, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "concrete"),))
    assert _step(sim, record(box, "box", tick=sim.tick, seq=1, actor=9)).outcomes[0].success


def test_room_for_passes_an_item_resting_on_the_extent_s_top_face():
    """Delta Trust TB2-1 (PR 3a): a body may stand on the top cell layer and drop its item there, at z = the extent's
    top. That point is in the cell above, outside the world, so no edit can bury it; every imagine crashed the tick."""
    sim = _world()
    _joined(sim)
    t = sim._body.start(sim.tick, tick_us=sim.config.tick_us, grid=world_of(sim).grid, binds=False)
    shape = world_of(sim).grid.shape
    (item,) = [r for r in t.items.rows.values() if r.holder == 0][:1]
    t.items.set(item, pos_mm=(item.pos_mm[0], item.pos_mm[1], shape[2] * t.solids().dx_mm))
    solid = np.zeros(shape, dtype=np.bool_)
    solid[:, :, -1] = True  # the top layer itself, under the item
    stage2.room_for(t, solid)


def test_an_imagine_after_a_leave_at_the_extent_s_top_drops_its_item_outside_the_world_and_applies():
    """Executor verify N-2 (PR 3a): the shipped path of the case above. A body joins standing on a roof whose top is
    the extent's top face (a spawn stands on what is under it), leaves, and its torch rests at z = 4800 mm, the cell
    above the world; an imagine on the floor then applies (the guard removed, it raised ``IndexError`` here)."""
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    top_m = scene["extent_m"][2]
    roof = {"kind": "box", "name": "roof", "material": "concrete", "min_m": [0.0, 1.6, top_m - 0.4]}
    scene["primitives"].append(roof | {"max_m": [1.2, 2.4, top_m]})  # two cells of the coarsest grid thick
    scene["spawns"][0]["at_m"] = [0.6, 2.0, top_m]
    sim = start(dataclasses.replace(docs, scene=scene))
    _joined(sim)
    assert _codes(_step(sim, Leave(apply_tick=sim.tick, actor_id=1))) == [None]
    assert [i["pos_mm"] for i in _items(sim) if i["pos_mm"][2] == round(top_m * 1000)] == [[600, 2000, 4800]]
    assert _codes(_step(sim, record(_BLOCK, "block", tick=sim.tick, seq=1, actor=9))) == [None]


@pytest.mark.parametrize(
    ("cell", "message"),
    [((15, 6, 2), "item 1 rests there"), ((3, 10, 3), "actor 1's body stands there"), ((3, 10, 12), None)],
)
def test_room_for_refuses_cells_that_bury_a_resting_item_or_block_a_body(cell, message):
    # O262: the extinguisher rests at (3000, 1200, 400) mm, in cell (15, 6, 2) at 0.2 m; the body stands at
    # (600, 2000, 400), and cell (3, 10, 3) is inside its cylinder; (3, 10, 12), at 2.4 m, is above its 1.8 m height.
    sim = _world()
    _joined(sim)
    t = sim._body.start(sim.tick, tick_us=sim.config.tick_us, grid=world_of(sim).grid, binds=False)
    solid = np.zeros(world_of(sim).grid.shape, dtype=np.bool_)
    solid[cell] = True
    if message is None:
        stage2.room_for(t, solid)
        return
    with pytest.raises(ActionRefused, match=message) as refused:
        stage2.room_for(t, solid)
    assert (refused.value.code, refused.value.field) == (RefusalCode.SPACE_TAKEN, "primitives")
