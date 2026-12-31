"""Imagined objects pass the world's rules, then become ordinary cells.

An object reaches the world as an ``imagine`` record through `Simulation.step` (stage 1 `imagination.parse`, stage 2
`imagination.judge` in the applier); the refusal paths are read through `imagination.validate`, which is stage 1 and
the same `judge`, so the two can't disagree.
"""

import copy
import dataclasses
from typing import Any

import numpy as np
import pytest

from maxim_overdrive import data
from simcore.core import imagination, intents, physics, reductions, topology
from simcore.core.config import T3
from simcore.core.digest import digest
from simcore.core.imagination import Imagine, Judged, SpecRejected, parse, validate
from simcore.core.inputs import WorldDocuments
from simcore.core.intents import LogRecord, Strike
from simcore.core.law import Load
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Box, Scene
from simcore.core.simulation import Simulation
from tests._log import documents, start
from tests._log import record as log_record
from tests._sim import act, imagine, make, physics_steps, record, world_of

BUDGET = data.action_limits().imagine  # the game data's imagination budget, a shipped world's
CRATE: dict[str, Any] = {
    "name": "imagined_crate",
    "primitives": [{"kind": "box", "min_m": [0, 0, 0], "max_m": [0.6, 0.6, 0.6], "material": "wood"}],
}


SCENE = Scene((3.0, 3.0, 2.0), (Box((0, 0, 0), (0.6, 3.0, 2.0), "concrete", "wall"),))


def _grid(dx_m, materials):
    return SCENE.build(materials, dx_m=dx_m)


def test_an_imagined_crate_is_destructible_like_any_other(dx_m, materials, limits):
    sim = make(SCENE, materials, dx_m=dx_m, limits=limits)
    # authored geometry
    assert validate(_grid(dx_m, materials), CRATE, (1.2, 1.2, 0.0), BUDGET) == pytest.approx(0.216 * 600)
    assert imagine(sim, CRATE, (1.2, 1.2, 0.0)).success
    g = world_of(sim).grid
    assert g.volume_m3(g.regions["imagined_crate"].cells) == pytest.approx(0.216, rel=1e-6)
    assert act(sim, "imagined_crate", Strike(5.0e6, 0.3, (1.5, 1.5, 0.3))).success
    assert reductions.region_integrity(g, "imagined_crate") < 1.0


@pytest.mark.parametrize(
    ("spec", "origin", "reason"),
    [
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "material": "unobtainium"}]},
            (1.2, 1.2, 0),
            "not a material",
        ),
        (CRATE, (0.0, 0.0, 0.0), "belongs to 'wall'"),  # judged from footprints before any cell is read
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "max_m": [2.0, 2.0, 2.0], "material": "steel"}]},
            (0.8, 0.8, 0),
            "too",
        ),
        ({"name": "nothing", "primitives": []}, (1.2, 1.2, 0), "at least one"),
        ({**CRATE, "name": ""}, (1.2, 1.2, 0), "name must be a printable string"),
        ({**CRATE, "name": 7}, (1.2, 1.2, 0), "name must be a printable string"),
        ({**CRATE, "name": " box"}, (1.2, 1.2, 0), "no outer spaces"),
        ({**CRATE, "name": "box "}, (1.2, 1.2, 0), "no outer spaces"),
        ({**CRATE, "name": "  "}, (1.2, 1.2, 0), "no outer spaces"),
        ({**CRATE, "name": "\tbox"}, (1.2, 1.2, 0), "no outer spaces"),
        ({**CRATE, "name": "wall"}, (1.2, 1.2, 0), "already exists"),
        (
            {**CRATE, "primitives": [{"kind": "box", "min_m": [0, 0, 0], "material": "wood"}]},
            (1.2, 1.2, 0),
            "malformed",
        ),
        ({**CRATE, "primitives": [{"kind": "torus", "material": "wood"}]}, (1.2, 1.2, 0), "malformed"),
        ({**CRATE, "primitives": [{**CRATE["primitives"][0], "material": "air"}]}, (1.2, 1.2, 0), "air"),
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "max_m": [0.01, 0.01, 0.01]}]},
            (1.21, 1.21, 0.01),
            "smaller than one cell",
        ),
        (CRATE, (10.0, 10.0, 0.0), "smaller than one cell|outside"),
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, 0, 0, 0]}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # 4 numbers
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, 0]}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # 2 numbers
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, 0, "a"]}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # "a"
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, 0, float("nan")]}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # nan
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, True, 0]}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # True
        ({**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": "000"}]}, (1.2, 1.2, 0), "malformed"),  # 000
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0.6, 0, 0]}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # exceed
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "material": 7}]},
            (1.2, 1.2, 0),
            "malformed",
        ),  # material name
        (
            {
                **CRATE,
                "primitives": [
                    {"kind": "cylinder", "center_xy_m": [0, 0], "radius_m": -0.2, "z_m": [0, 1], "material": "wood"}
                ],
            },
            (1.2, 1.2, 0),
            "malformed.*radius_m must be above 0",
        ),
        # Shapes an LLM can produce that are not numbers, lists or mappings where they should be.
        ({**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, 0, 10**400]}]}, (1.2, 1.2, 0), "malformed"),
        (
            {
                **CRATE,
                "primitives": [
                    {"kind": "cylinder", "center_xy_m": [0, 0], "radius_m": 10**400, "z_m": [0, 1], "material": "wood"}
                ],
            },
            (1.2, 1.2, 0),
            "malformed",
        ),
        ({**CRATE, "primitives": "box"}, (1.2, 1.2, 0), "malformed.*must be a list"),
        ({**CRATE, "primitives": {"a": 1}}, (1.2, 1.2, 0), "malformed.*must be a list"),
        ({**CRATE, "primitives": ["box"]}, (1.2, 1.2, 0), "malformed.*must be a mapping"),
        ({**CRATE, "primitives": [{**CRATE["primitives"][0], "name": ["x"]}]}, (1.2, 1.2, 0), "malformed.*name"),
        (CRATE, (float("nan"), 0.0, 0.0), "malformed.*origin_m"),
        (CRATE, (float("inf"), 0.0, 0.0), "malformed.*origin_m"),
        (CRATE, (1e308, 0.0, 0.0), "malformed"),  # adding the offset collapses the box
        (CRATE, (1.2, 1.2), "malformed.*origin_m"),
        (CRATE, "abc", "malformed.*origin_m"),
        (["not", "a", "spec"], (1.2, 1.2, 0), "must be a mapping"),
        (
            {**CRATE, "primitives": [{**CRATE["primitives"][0], "max_m": [1e308, 1e308, 1e308]}]},
            (1.2, 1.2, 0),
            "too large|too heavy|within 1000 of 0",
        ),
    ],
)
def test_the_world_refuses_impossible_objects(dx_m, materials, spec, origin, reason):
    with pytest.raises(SpecRejected, match=reason):
        validate(_grid(dx_m, materials), spec, origin, dataclasses.replace(BUDGET, max_mass_kg=500, max_extent_m=1.5))


def test_an_imagined_cylinder_lands_where_it_was_placed(dx_m, materials, limits):
    sim = make(SCENE, materials, dx_m=dx_m, limits=limits)
    barrel = {
        "name": "barrel",
        "primitives": [
            {"kind": "cylinder", "center_xy_m": [0.0, 0.0], "radius_m": 0.3, "z_m": [0.0, 0.8], "material": "wood"}
        ],
    }
    mass = validate(_grid(dx_m, materials), barrel, (2.0, 2.0, 0.0), BUDGET)
    assert mass == pytest.approx(np.pi * 0.3**2 * 0.8 * materials.by_name["wood"].density_kg_m3)
    assert imagine(sim, barrel, (2.0, 2.0, 0.0)).success
    g = world_of(sim).grid
    idx = np.argwhere(g.regions["barrel"].cells)
    centre_m = (idx.mean(axis=0) + 0.5) * g.dx
    assert centre_m[:2] == pytest.approx([2.0, 2.0], abs=g.dx / 2)  # offset by the origin, not left at (0, 0)


def test_numpy_scalars_are_numbers(dx_m, materials):
    g = _grid(dx_m, materials)
    crate = {**CRATE, "primitives": [{**CRATE["primitives"][0], "max_m": [np.int64(1), np.float64(0.6), 0.6]}]}
    assert validate(g, crate, (np.float32(1.2), 1.2, 0), BUDGET) == pytest.approx(0.36 * 600)


def test_a_space_an_unnamed_solid_fills_is_occupied_and_refusing_it_changes_nothing(dx_m, materials, limits):
    # No footprint claims an unnamed solid, so only the cells can say the space is taken: stage 2 reads them inside the
    # tick's window, and refuses before any request is made.
    slab = Box((1.0, 1.0, 0.0), (2.0, 2.0, 0.4), "concrete")
    sim = make(Scene((3.0, 3.0, 2.0), (slab,)), materials, dx_m=dx_m, limits=limits)
    g = world_of(sim).grid
    before, version = g.material.copy(), g.topology_version
    above = {"min_m": [0, 0, 1.0], "max_m": [0.4, 0.4, 1.4], "material": "concrete"}  # free, and first in the spec
    two = {"name": "two", "primitives": [above, CRATE["primitives"][0]]}  # the crate's cells are the slab's
    refused = imagine(sim, two, (1.2, 1.2, 0.0))
    assert (refused.success, refused.code, refused.error) == (False, RefusalCode.SPACE_TAKEN, "that space is occupied")
    assert np.array_equal(g.material, before)
    assert "two" not in g.regions
    assert g.topology_version == version


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `place-accepts-an-object-that-loses-most-of-its-geometry-or` (docs/known_gaps.md): "
    "imagination.judge never checks the placed bounds against the grid, so a crate placed 0.3 m below the floor "
    "is accepted and clipped (docs/known_gaps.md). A bounds refusal in judge, stage 2 of the imagine intent, "
    "flips this gate.",
)
def test_an_object_partly_outside_the_world_is_refused(dx_m, materials):
    g = _grid(dx_m, materials)
    try:
        validate(g, CRATE, (1.2, 1.2, -0.3), BUDGET)
    except SpecRejected:
        return
    raise AssertionError("a crate 0.3 m below the floor was placed")


# -- imagine as an intent kind (sim_core.md §13; boundaries.md §6.1, §6.2) --------------------------------------------


def test_an_imagined_object_enters_as_a_record_in_its_ticks_window_and_frame(materials, limits):
    sim = make(SCENE, materials, dx_m=0.2, limits=limits)
    g = world_of(sim).grid
    version, tick = g.topology_version, sim.tick
    report = sim.step([record(parse(CRATE, (1.2, 1.2, 0.0), BUDGET), "imagined_crate", tick=tick)])
    (outcome,) = report.outcomes
    assert (outcome.affordance, outcome.success, outcome.effects) == ("imagine", True, ())
    assert g.topology_version == version + 1  # the record's one batch: paints and the name
    assert report.work.windows_opened == 1
    frame = sim.frames.latest
    assert frame.tick == tick
    assert frame.cells.material[g.regions["imagined_crate"].cells].min() > 0  # the crate is in this tick's frame


def test_one_records_stage_2_and_its_loads_are_one_topology_batch(materials):
    """sim_core.md §5.1: a record's apply (its stage 2 and its loads) is one batch, so it bumps topology_version once
    however many of its parts edit cells. No action has both today, so the record's two halves are built by hand: an
    imagined crate's requests and a strike's load on the wall."""
    g = _grid(0.2, materials)
    judged = imagination.judge(g, parse(CRATE, (1.8, 1.8, 0.0), BUDGET), BUDGET)
    assert isinstance(judged, Judged)
    assert judged.name == "imagined_crate"
    assert judged.mass_kg == pytest.approx(0.216 * 600)
    orchestrator = physics.Physics(g)
    with g.writing(writer=None):
        version = g.topology_version
        (effect,) = orchestrator.resolve_loads(
            (Load("strike", (0.3, 1.5, 1.0), 5.0e7, 0.3),), imagination.requests(g, judged)
        )
        assert effect.destroyed_cells > 0
        assert g.regions["imagined_crate"].cells.any()
        assert g.topology_version == version + 1


def test_a_refused_imagine_leaves_the_next_physics_ticks_work_as_if_it_never_came(materials, limits):
    """The PR 4a deferral: a `place` refused inside its own window once moved the next physics tick's work counters.
    Every input is a record now, and each tick's window ends by warming the caches, so the next physics tick's work
    can't move (round 1 E3); what a refusal could still change is the cells, so those are held too."""
    slab = Scene((3.0, 3.0, 2.0), (Box((1.0, 1.0, 0.0), (2.0, 2.0, 0.4), "concrete"),))
    occupied = {"name": "box", "primitives": [CRATE["primitives"][0]]}
    refused, quiet = make(slab, materials, dx_m=0.2, limits=limits), make(slab, materials, dx_m=0.2, limits=limits)
    assert imagine(refused, occupied, (1.2, 1.2, 0.0)).code is RefusalCode.SPACE_TAKEN
    quiet.step(())
    assert physics_steps(refused, 1)[0].work == physics_steps(quiet, 1)[0].work
    left, right = world_of(refused).grid, world_of(quiet).grid
    assert left.topology_version == right.topology_version
    assert np.array_equal(left.material, right.material)  # the refusal changed no cell


def test_an_imagine_record_names_the_object_it_imagines(materials):
    action = parse(CRATE, (1.2, 1.2, 0.0), BUDGET)
    assert record(action, "imagined_crate", tick=1).kind_rank == intents.KIND_RANK["imagine"] == 30
    with pytest.raises(Refused, match="target is the name"):
        LogRecord(apply_tick=1, apply_us=0, actor_id=1, seq=0, kind="imagine", target="wall", params=action)
    with pytest.raises(Refused, match="params must be its typed action"):
        LogRecord(apply_tick=1, apply_us=0, actor_id=1, seq=0, kind="strike", target="crate", params=action)


@pytest.mark.parametrize(
    ("build", "reason"),
    [
        (lambda p: Imagine("crate", (0.0, 0.0, 0.0), [p]), "tuple of primitives"),  # type: ignore[arg-type]
        (lambda p: Imagine("crate", (0.0, 0.0, 0.0), ({"kind": "box"},)), "tuple of primitives"),  # type: ignore[arg-type]
        (lambda p: Imagine("crate", (0.0, 0.0, 0.0), ()), "at least one primitive"),
        (lambda p: Imagine(" crate", (0.0, 0.0, 0.0), (p,)), "no outer spaces"),
        (lambda p: Imagine("crate", (float("nan"), 0.0, 0.0), (p,)), "malformed.*origin_m"),
        (lambda p: Imagine("crate", (1e308, 0.0, 0.0), (p,)), "malformed"),
    ],
)
def test_a_hand_built_imagine_is_held_to_stage_1s_rules(build, reason):
    with pytest.raises(SpecRejected, match=reason):
        build(Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"))


def test_stage_1_reads_no_world_and_stage_2_judges_against_the_world_now(materials, limits):
    action = parse({**CRATE, "name": "wall"}, (1.2, 1.2, 0.0), BUDGET)  # no world: the clash is stage 2's
    action.check(limits, tick_us=T3.tick_us)  # no ActionLimits ceiling for an imagined object: its budget is stage 2's
    assert (action.name, action.origin_m) == ("wall", (1.2, 1.2, 0.0))
    (placed,) = action.placed
    assert isinstance(placed, Box)
    assert placed.min_m == (1.2, 1.2, 0.0)
    sim = make(SCENE, materials, dx_m=0.2, limits=limits)
    assert act(sim, "wall", action).code is RefusalCode.NAME_TAKEN
    heavy = Imagine("heavy", (1.2, 1.2, 0.0), (Box((0, 0, 0), (1.0, 1.0, 1.0), "concrete"),))  # 2,400 kg
    assert act(sim, "heavy", heavy).code is RefusalCode.OVER_BUDGET  # stage 2 holds it to the world's budget
    assert imagine(sim, CRATE, (1.2, 1.2, 0.0)).success  # 129.6 kg: within the world's budget (its data's)


def test_stage_2_holds_a_hand_built_imagine_to_the_worlds_count_budget(materials, limits):
    """Round 1 E1: a hand-built `Imagine` (a host's, 6c's log decoder's) meets no stage 1, so stage 2 counts it."""
    sim = make(SCENE, materials, dx_m=0.2, limits=limits)
    boxes = tuple(Box((0.1 * i, 0.0, 0.0), (0.1 * i + 0.1, 0.1, 0.1), "wood") for i in range(33))
    many = act(sim, "many", Imagine("many", (1.0, 1.0, 0.0), boxes))
    assert (many.code, many.field, many.error) == (
        RefusalCode.OVER_BUDGET,
        "primitives",
        "too many primitives: 33, the limit is 32",
    )
    assert "many" not in world_of(sim).grid.regions


def test_a_name_budget_longer_than_a_record_target_is_refused():
    """Round 1 W3: a name is its record's target, an identity key of at most 64 characters, so no budget may let
    stage 1 accept a longer one that the record would then refuse with another exception."""
    with pytest.raises(Refused, match="max_name_chars must be"):
        dataclasses.replace(BUDGET, max_name_chars=65)
    assert dataclasses.replace(BUDGET, max_name_chars=64).max_name_chars == 64


def test_the_origin_is_judged_before_the_primitives():
    """Round 1 E5: `place`'s order, kept at stage 1: a bad origin is refused as the origin's even when a primitive
    is malformed too."""
    bad = {**CRATE, "primitives": [{**CRATE["primitives"][0], "min_m": [0, 0]}]}
    with pytest.raises(SpecRejected, match=r"malformed.*origin_m"):
        parse(bad, (float("nan"), 0.0, 0.0), BUDGET)


def test_a_primitive_subclass_is_refused():
    """Round 1 T2: only a Box or a Cylinder itself: a subclass could skip their checks and be logged as the spec."""

    class Lid(Box):
        pass

    with pytest.raises(SpecRejected, match="tuple of primitives"):
        Imagine("crate", (0.0, 0.0, 0.0), (Lid((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))


def test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records(materials, limits, monkeypatch):
    """Round 1 E2 and T1: Topology refuses a region past the u16 id range inside the window, which would abort the
    tick; stage 2 refuses it first, with a code, so the tick and its other records stand. The cap is lowered here to
    the regions the scene names."""
    from simcore.core import grid as cells  # noqa: PLC0415

    sim = make(SCENE, materials, dx_m=0.2, limits=limits)
    monkeypatch.setattr(cells, "MAX_REGION_ID", len(world_of(sim).grid.regions) + 1)  # room for one more: accepted
    assert imagine(sim, {**CRATE, "name": "first"}, (2.0, 2.0, 0.0)).success  # delta DE3: the boundary's other side
    tick, crate = sim.tick, parse(CRATE, (1.2, 1.2, 0.0), BUDGET)
    fire = record(intents.Ignite(1.0e3, 0.3), "wall", tick=tick, actor=1)
    report = sim.step([fire, record(crate, "imagined_crate", tick=tick, actor=2)])
    lit, refused = report.outcomes
    assert lit.success
    assert (refused.code, refused.error) == (RefusalCode.OUT_OF_RANGE, "this world holds as many regions as it can (2)")
    assert sim.tick == tick + 1
    assert "imagined_crate" not in world_of(sim).grid.regions


@pytest.mark.parametrize("name", ["\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645", "\u0915\u094d\u200d\u0937"])
def test_a_name_the_record_would_refuse_is_refused_at_stage_1(name):
    """Delta DW1: the region name rule lets a zero-width joiner through (it joins Persian and Indic words); the record's
    target, an identity key, refuses it. Stage 1 holds the name to both, so a host gets a SpecRejected, not another
    exception from building the record, and the validator's verdict is the record's."""
    with pytest.raises(SpecRejected) as refused:
        parse({**CRATE, "name": name}, (1.2, 1.2, 0.0), BUDGET)
    assert refused.value.code is RefusalCode.BAD_IDENTITY_KEY


# -- the budget is game data (O178 Q5; boundaries §12 item 4) ----------------------------------------------------------

# 0.5 x 0.5 x 0.6 m of concrete: 360 kg, inside the shipped 500 kg and past half of it, in the alley's open floor
SLAB = Imagine("slab", (3.0, 1.5, 0.4), (Box((0.0, 0.0, 0.0), (0.5, 0.5, 0.6), "concrete"),))


def _documents_with_mass_budget(max_mass_kg: float) -> WorldDocuments:
    docs = documents()
    actions = copy.deepcopy(docs.actions)
    assert isinstance(actions, dict)
    actions["imagine"]["max_mass_kg"] = max_mass_kg
    return dataclasses.replace(docs, actions=actions)


def test_stage_2_judges_against_the_budget_its_worlds_data_gives():
    """The wiring, proved by a plant: a world whose data allows half the shipped mass refuses, through `step`, an
    object the shipped data's world accepts, and names a different budget in its header."""
    shipped, halved = start(), start(_documents_with_mass_budget(BUDGET.max_mass_kg / 2))
    assert halved.limits.imagine == dataclasses.replace(BUDGET, max_mass_kg=BUDGET.max_mass_kg / 2)
    (accepted,) = shipped.step([log_record(SLAB, "slab", tick=1, seq=1)]).outcomes
    (refused,) = halved.step([log_record(SLAB, "slab", tick=1, seq=1)]).outcomes
    assert accepted.success
    assert (refused.success, refused.code) == (False, RefusalCode.OVER_BUDGET)
    assert shipped.identity["budget"] == digest(dataclasses.asdict(BUDGET))
    assert halved.identity["budget"] != shipped.identity["budget"]


def test_a_checkpoint_refuses_documents_whose_budget_differs():
    sim = start()
    sim.step(())
    with pytest.raises(Refused, match="action limits") as caught:
        Simulation.restore(sim.checkpoint(), documents=_documents_with_mass_budget(BUDGET.max_mass_kg / 2), tables={})
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_the_test_only_budget_is_the_game_datas():
    """`DEFAULT_BUDGET` has no reader under src/; the stage 1c spike still reads it (its move is stage 1c's next build
    step's). It must stay the data's value, so the spike judges at the budget the game ships."""
    assert imagination.DEFAULT_BUDGET == BUDGET


def test_validate_and_the_action_limits_take_a_budget_never_a_default_or_a_mapping(materials):
    with pytest.raises(TypeError):
        validate(_grid(0.2, materials), CRATE, (1.2, 1.2, 0.0))  # type: ignore[call-arg]
    shipped = data.action_limits()
    with pytest.raises(TypeError, match="imagine must be a Budget"):
        dataclasses.replace(shipped, imagine=dataclasses.asdict(shipped.imagine))  # type: ignore[arg-type]


def test_an_objects_solid_cells_are_the_union_its_requests_name(materials):
    # O262: stage 2 refuses an object whose cells bury something, so the cells it checks must be the ones painted.
    g = _grid(0.2, materials)
    spec = Imagine(
        "arch", (1.2, 1.2, 0.0), (Box((0, 0, 0), (0.4, 0.4, 0.8), "wood"), Box((0.2, 0, 0.6), (0.8, 0.4, 0.8), "wood"))
    )
    judged = imagination.judge(g, spec, BUDGET)
    (named,) = [r for r in imagination.requests(g, judged) if isinstance(r, topology.NameRegion)]
    cells = imagination.solid_cells(judged)
    assert np.array_equal(cells, np.logical_or.reduce([p.mask(g) for p in judged.placed]))  # built apart, here
    assert np.array_equal(named.mask, cells)
    assert cells.sum() > max(p.mask(g).sum() for p in judged.placed)  # both primitives count
    assert not cells.flags.writeable
