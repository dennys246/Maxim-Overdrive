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

from simcore.core import acts
from simcore.core.applier import Outcome
from simcore.core.body.world import Event
from simcore.core.imagination import Imagine
from simcore.core.intents import Record, Strike
from simcore.core.lines import Join, Leave
from simcore.core.refusals import RefusalCode
from simcore.core.scene import Box
from simcore.core.simulation import Simulation, TickReport
from tests._log import INSTANCE, WALL_POINT, act, documents, join, record, start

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


def test_a_join_is_refused_by_id_then_spawn_then_space_and_changes_nothing():
    sim = _world()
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
    # an occupied spawn, and a solid there refuses it.
    assert _codes(_step(sim, join(3, tick=sim.tick, key="c"))) == [None]
    _step(sim, record(_BLOCK, "block", tick=sim.tick, seq=1, actor=9))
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
    # Over the crouched head (1.6 m) and under the standing one (2.2 m): 1.8 m to 2.0 m above the world's floor.
    roof = Imagine("roof", (0.3, 1.7, 1.8), (Box((0.0, 0.0, 0.0), (0.6, 0.6, 0.2), "wood"),))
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
    restored = Simulation.restore(sim.checkpoint(), documents=sim_documents(sim))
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
