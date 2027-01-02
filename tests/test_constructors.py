"""Validation lives in constructors, frozen means deep, budgets come before allocation, echo is bounded.

Boundaries §5.1: holding an instance is proof it is valid, so each type refuses an invalid value whoever builds it.
§5.4: a gate checks its budgets before it allocates, and every value it echoes goes through ``checks.shown``.
"""

from __future__ import annotations

import dataclasses
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from maxim_overdrive import data
from simcore.core.applier import Applier, Outcome
from simcore.core.checks import finite_real, finite_vector, known_keys, shown, whole_number
from simcore.core.config import T3
from simcore.core.imagination import Budget, SpecRejected, validate
from simcore.core.intents import Action, Extinguish, Ignite, Strike
from simcore.core.law import LoadEffect
from simcore.core.materials import MaterialTable
from simcore.core.physics import Physics
from simcore.core.scene import Box, Scene
from simcore.core.world import World
from simcore.protocol.tiers import RIG_PROFILE, RigProfile
from tests._sim import act, make, no_fuel, world_of

ROOT = Path(__file__).resolve().parents[1]
LIMITS = data.action_limits()
BUDGET = LIMITS.imagine  # the game data's imagination budget, a shipped world's
MATERIALS = data.materials()
WOOD = MATERIALS["wood"]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"density_kg_m3": 0.0}, "density_kg_m3 must be at least 0.05"),  # it divides: rho*cp
        ({"specific_heat_j_kgk": -1.0}, "specific_heat_j_kgk must be at least 100"),
        ({"conductivity_w_mk": -0.1}, "conductivity_w_mk must be at least 0"),
        ({"fracture_energy_j_m3": -1.0}, "fracture_energy_j_m3 must be at least 0"),
        ({"degrade_rate_per_s_per_100c": -1.0}, "degrade_rate_per_s_per_100c must be at least 0"),
        ({"density_kg_m3": math.nan}, "density_kg_m3 must be a finite number"),
        ({"degrade_above_c": math.inf}, "degrade_above_c must be a finite number"),
        ({"id": 256}, "id must be from 0 to 255, got 256"),
        ({"id": -1}, "id must be from 0 to 255"),
        ({"id": 1.5}, "id must be a whole number"),
        ({"name": ""}, "a material.s name must be a printable string"),
        ({"color_rgb": (0, 0, 256)}, "color_rgb must be from 0 to 255"),
        ({"color_rgb": (0, 0)}, "color_rgb must be three whole numbers"),
        ({"color_rgb": "red"}, "color_rgb must be three whole numbers"),
    ],
)
def test_a_material_refuses_what_no_physics_can_use(change, message):
    with pytest.raises(ValueError, match=message):
        dataclasses.replace(WOOD, **change)


def test_a_material_table_holds_materials_by_their_own_names():
    with pytest.raises(ValueError, match="'oak' must be a Material of that name"):
        MaterialTable({**MATERIALS.by_name, "oak": WOOD})
    with pytest.raises(ValueError, match="must be a Material"):
        MaterialTable({**MATERIALS.by_name, "x": object()})  # type: ignore[dict-item]


def test_a_built_material_is_normalized_to_plain_values():
    m = dataclasses.replace(WOOD, id=np.int64(4), density_kg_m3=np.float32(600), color_rgb=[1, 2, 3])  # type: ignore[arg-type]
    assert (type(m.id), type(m.density_kg_m3), m.color_rgb) == (int, float, (1, 2, 3))


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"max_mass_kg": math.nan}, "max_mass_kg must be a finite number"),  # nan once removed the mass limit
        ({"max_mass_kg": 0.0}, "max_mass_kg must be above 0"),
        ({"max_extent_m": -1.0}, "max_extent_m must be above 0"),
        ({"max_primitives": 0}, "max_primitives must be from 1 to 4096"),
        ({"max_primitives": 2.5}, "max_primitives must be a whole number"),
        ({"max_name_chars": True}, "max_name_chars must be a whole number"),
    ],
)
def test_a_budget_refuses_a_limit_that_is_no_limit(kwargs, message):
    with pytest.raises(ValueError, match=message):
        Budget(**kwargs)


@pytest.mark.parametrize("name", ["", "   ", 7, None])
def test_a_rig_profile_needs_a_name(name):
    with pytest.raises(ValueError, match=r"a rig profile\.name must be a printable string"):
        RigProfile(name)


def _grid():
    return Scene((3.0, 3.0, 2.0)).build(MATERIALS, dx_m=0.2)


def test_too_many_primitives_are_refused_before_any_is_built_or_voxelized():
    g = _grid()
    prim: dict[str, Any] = {"min_m": [0, 0, 0], "max_m": [0.01, 0.01, 0.01], "material": "wood"}
    spec = {"name": "dust", "primitives": [prim] * 1000}  # 1,000 one-centimetre boxes: once ~5 GB at max
    with pytest.raises(SpecRejected, match="too many primitives: 1000, the limit is 32"):
        validate(g, spec, (1.0, 1.0, 0.0), BUDGET)
    assert validate(g, {**spec, "primitives": [{**prim, "max_m": [0.2, 0.2, 0.2]}] * 32}, (1.0, 1.0, 0.0), BUDGET) > 0


def test_a_name_past_its_budget_is_refused_and_never_echoed_whole():
    with pytest.raises(SpecRejected, match="name is at most 64 characters") as exc:
        validate(_grid(), {"name": "x" * 10_000, "primitives": []}, (1.0, 1.0, 0.0), BUDGET)
    assert len(str(exc.value)) < 200


HOSTILE: list[object] = ["x" * 100_000, 10**5000, [1] * 100_000, {"k" * 1000: 1}]


@pytest.mark.parametrize("value", HOSTILE, ids=["long-str", "huge-int", "long-list", "long-key"])
def test_every_check_echoes_a_hostile_value_bounded(value):
    calls = [
        lambda: finite_real(value, "v"),
        lambda: finite_vector(value, 3, "v"),
        lambda: RIG_PROFILE.read({"version": value}, "v"),
    ]
    if not isinstance(value, int):  # a huge int is a whole number, rightly
        calls.append(lambda: whole_number(value, "v"))
    for call in calls:
        with pytest.raises(ValueError, match=r"^v ") as exc:
            call()
        assert len(str(exc.value)) < 200


def test_unknown_keys_are_listed_bounded_however_many_there_are():
    with pytest.raises(ValueError, match="unknown key") as exc:
        known_keys({f"k{i}": 1 for i in range(100_000)}, "thing", required=())
    assert len(str(exc.value)) < 300
    assert "and 99992 more" in str(exc.value)
    with pytest.raises(ValueError, match=r"unknown key\(s\) \[<an integer of about"):
        known_keys({10**5000: 1}, "thing", required=())


def test_shown_bounds_length_and_survives_an_int_too_long_to_print():
    assert len(shown("x" * 10_000)) < 50
    assert shown(10**5000).startswith("<an integer of about 50")
    assert shown(12345) == "12345"


# -- stage 2: the applier's world checks ------------------------------------------------------------------------------


_ROOM_SCENE = Scene(
    (3.0, 3.0, 2.0),
    (Box((0.0, 0.0, 0.0), (1.0, 3.0, 2.0), "air", "room"), Box((1.2, 1.2, 0), (1.8, 1.8, 0.6), "wood", "crate")),
)


def _world():
    return World(_ROOM_SCENE.build(MATERIALS, dx_m=0.2), limits=LIMITS, fuel=no_fuel())


def _sim():
    return make(_ROOM_SCENE, MATERIALS, dx_m=0.2, limits=LIMITS)


def _apply(w: World, region: object, action: Action) -> Outcome:
    """The applier's region checks, inside the tick's window, as `Applier.apply_record` reaches them for a v0 record: a
    region that is not a name never reaches them through a record (`LogRecord` refuses it), so these tests call the
    region path directly."""
    resolve = Physics(w.grid).resolve_loads
    with w.writing(cells=isinstance(action, Strike)) as sources:
        applier = Applier(w, tick_us=T3.tick_us)
        return applier._region_act(region, action, sources=sources, resolve=resolve)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("region", "message"),
    [("door", "there is no 'door' in this world"), ("room", "the room is air: there is no structure to act on")],
)
def test_the_applier_refuses_a_region_it_cannot_act_on_and_changes_nothing(region, message):
    sim = _sim()
    frame = sim.frames.latest
    for action in (Strike(1.0, 0.2, None), Ignite(1.0, 0.3)):
        out = act(sim, region, action)
        assert (out.success, out.error) == (False, message)
    # A refusal-only tick publishes its frame (sim_core.md §4), whose cells are the ones before it.
    assert sim.frames.latest.sequence == frame.sequence + 2
    for name in ("material", "integrity", "temperature"):
        assert np.array_equal(getattr(sim.frames.latest.cells, name), getattr(frame.cells, name)), name
    assert dict(world_of(sim).sources) == {}


def test_a_tick_s_records_reach_the_world_through_apply_record_alone(monkeypatch):
    """Stage 2's one way in (Architecture N2, 5b PR (2)): each record of the tick, in its order, and the refusal it
    returns is the record's outcome."""
    seen: list[object] = []
    real = Applier.apply_record

    def spy(self: Applier, record: Any, t: Any, **kwargs: Any) -> Outcome:
        seen.append(record)
        return real(self, record, t, **kwargs)

    monkeypatch.setattr(Applier, "apply_record", spy)
    sim = _sim()
    out = act(sim, "door", Strike(1.0, 0.2, None))
    assert [type(r.params) for r in seen] == [Strike]  # type: ignore[attr-defined]
    assert (out.success, out.error) == (False, "there is no 'door' in this world")


def test_an_outcome_reports_the_applied_values_and_is_read_only():
    out = act(_sim(), "crate", Strike(1e3, 0.2, (1.5, 1.5, 0.3)))
    assert out.success
    assert dict(out.params) == {"energy_j": 1e3, "sigma_m": 0.2, "point_m": [1.5, 1.5, 0.3]}
    # The strike's effect, a host-side value in the tick's report (sim_core.md §4): one frozen LoadEffect.
    (effect,) = out.effects
    assert isinstance(effect, LoadEffect)
    with pytest.raises(TypeError):
        out.params["x"] = 1.0  # type: ignore[index]
    with pytest.raises(dataclasses.FrozenInstanceError):
        effect.absorbed_j = 1.0  # type: ignore[misc]


def test_extinguish_puts_out_the_fire_it_names_and_publishes_its_after_frame():
    sim = _sim()
    assert act(sim, "crate", Ignite(1000.0, 0.3)).success
    lit = sim.frames.latest.sequence
    out = act(sim, "crate", Extinguish())
    assert (out.success, out.error, dict(world_of(sim).sources)) == (True, None, {})
    # Every tick that applies a record has its after-frame, stamped with the tick (delta review, D2; sim_core.md §4).
    assert (sim.frames.latest.sequence, sim.frames.latest.tick) == (lit + 1, 2)
    again = act(sim, "crate", Extinguish())
    assert (again.success, again.error) == (False, "nothing is burning on the crate")


def test_the_material_table_is_read_only_by_id_too():
    assert MATERIALS.by_id[WOOD.id] is WOOD
    with pytest.raises(TypeError):
        MATERIALS.by_id[99] = WOOD  # type: ignore[index]


# -- the bounded echo is deterministic (step 3b review, Architecture S4) ----------------------------------------------


class _Thing:
    pass


def test_an_object_echoes_as_its_type_never_its_address():
    assert shown(_Thing()) == "<a _Thing>"
    assert shown([1, _Thing(), "a"]) == "[1, <a _Thing>, 'a']"
    assert shown(np.float64(1.5)) == "1.5"  # a numpy scalar's value is run-independent (delta review, N-c)
    assert (shown(True), shown(None), shown(2.5), shown(b"x")) == ("True", "None", "2.5", "<a bytes>")
    from simcore.core.intents import parse_action  # noqa: PLC0415

    with pytest.raises(ValueError, match=r"got <a _Thing>$"):
        parse_action("strike", {"energy_j": _Thing()}, LIMITS, tick_us=T3.tick_us)


SEEDED_ECHO = (
    "from simcore.core.checks import shown\n"
    "print(shown(frozenset({'a', b'x', 'bb', b'yy', 1, None})), shown({'b', 'a', 'c'}), shown({2: 0, 'k': 1}))"
)


def test_a_set_echoes_in_the_same_order_under_every_hash_seed():
    here = shown(frozenset({1, "a", 2.5, b"x", None}))
    assert here == shown(frozenset({None, b"x", 2.5, "a", 1}))
    outs = set()
    for seed in ("0", "1", "2", "3"):  # each orders this mixed set of str and bytes differently (probed)
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": str(ROOT / "src")}
        run = subprocess.run(
            [sys.executable, "-c", SEEDED_ECHO], cwd=ROOT, env=env, capture_output=True, text=True, check=True
        )
        outs.add(run.stdout)
    assert len(outs) == 1, outs


# -- budgets before allocation, bounded refusals (step 3b review, Trust S4, N5, N6, N8) --------------------------------


def _no_masks(monkeypatch):
    def refuse(self, grid):
        raise AssertionError("a mask was computed before the analytic budgets")

    monkeypatch.setattr(Box, "mask", refuse)


@pytest.mark.parametrize(
    ("box", "reason"),
    [
        ({"min_m": [0, 0, 0], "max_m": [10.0, 0.4, 0.4], "material": "wood"}, "too large: 10.00 m across"),
        ({"min_m": [0, 0, 0], "max_m": [1.5, 1.5, 1.5], "material": "steel"}, "too heavy"),
        (
            {"min_m": [0, 0, 0], "max_m": [0.4, 0.4, 0.4], "material": "wood", "at": (0.1, 1.0, 0.0)},
            "belongs to 'wall'",
        ),
    ],
)
def test_extent_mass_and_ownership_are_refused_before_any_mask_is_built(monkeypatch, box, reason):
    wall = Box((0.0, 0.0, 0.0), (0.6, 3.0, 2.0), "concrete", "wall")
    g = Scene((3.0, 3.0, 2.0), (wall,)).build(MATERIALS, dx_m=0.2)
    origin = box.pop("at", (1.0, 1.0, 0.0))
    _no_masks(monkeypatch)
    with pytest.raises(SpecRejected, match=reason):
        validate(g, {"name": "x", "primitives": [box] * 32}, origin, BUDGET)


def test_the_applier_echoes_a_hostile_region_bounded():
    out = _apply(_world(), "x" * 10_000, Strike(1.0, 0.2, None))
    assert out.error is not None
    assert len(out.error) < 200


def test_a_point_too_long_to_count_is_refused_as_an_action():
    from simcore.core.acts import ActionRefused  # noqa: PLC0415

    with pytest.raises(ActionRefused, match="point_m"):
        Strike(1.0, 0.2, range(10**20))  # type: ignore[arg-type]


def test_a_material_built_directly_refuses_a_zero_density():
    from simcore.core.materials import Material  # noqa: PLC0415

    with pytest.raises(ValueError, match=r"density_kg_m3 must be at least 0\.05"):
        Material("x", 9, 0.0, 1.0, 1.0, 1.0, None, 0.0, (0, 0, 0))


def test_a_set_echoes_sorted_and_bounded_in_process():
    assert (shown(set()), shown(frozenset())) == ("set()", "frozenset()")
    assert shown({"b", "a", "c"}) == "{'a', 'b', 'c'}"
    assert shown(set(range(100))).endswith(", ...}")


# -- delta review: the applier's string check (Executor S-c), echoes (N-c, Trust D-N5), refusal formats (D-N2) --------


@pytest.mark.parametrize("region", [["crate"], {"a": 1}, 7, None])
def test_the_applier_refuses_a_region_that_is_not_a_name(region):
    out = _apply(_world(), region, Ignite(1.0, 0.3))
    assert (out.success, out.error) == (False, f"there is no {shown(region)} in this world")


def test_a_numpy_scalar_echoes_its_value_and_a_huge_set_echoes_its_size_without_sorting():
    assert (shown(np.float64(1.5)), shown(np.int64(7)), shown(np.bool_(True))) == ("1.5", "7", "True")
    assert shown([np.float64("nan")]) == "[nan]"
    assert shown([np.bool_(True)]) == "[True]"  # nested, reprlib dispatches by type name (delta 2, Trust D2-N2)
    assert shown(set(range(10**5))) == "<a set of 100000>"


def test_size_and_mass_refusals_read_as_plain_numbers():
    ends = [
        {"min_m": [-999.9, 0, 0], "max_m": [-999.5, 0.4, 0.4], "material": "wood"},
        {"min_m": [999.5, 0, 0], "max_m": [999.9, 0.4, 0.4], "material": "wood"},
    ]  # 1,999.8 m apart: ".3g" read it as "2e+03" (delta review, Trust D-N2)
    with pytest.raises(SpecRejected, match=r"too large: 1999\.80 m across"):
        validate(_grid(), {"name": "x", "primitives": ends}, (0.0, 0.0, 0.0), BUDGET)


def test_a_material_built_in_code_keeps_the_files_name_rule():
    """Architecture A9, Wire N4: " wood" built directly but couldn't be loaded from a file."""
    from simcore.core.materials import Material  # noqa: PLC0415
    from simcore.core.refusals import RefusalCode, Refused  # noqa: PLC0415

    with pytest.raises(Refused) as caught:
        Material(" wood", 9, 1.0, 1.0, 1.0, 1.0, None, 0.0, (0, 0, 0))
    assert caught.value.code is RefusalCode.BAD_NAME


def test_the_gates_that_were_left_uncoded_now_answer_with_a_code():
    """Architecture A4, Trust T1-N4."""
    from maxim_overdrive import data  # noqa: PLC0415
    from simcore.core.refusals import RefusalCode, Refused  # noqa: PLC0415
    from simcore.core.world import HeatSource  # noqa: PLC0415

    with pytest.raises(Refused) as caught:
        HeatSource((0.0, 0.0, 0.0), 0.0, 1.0)
    assert caught.value.code is RefusalCode.OUT_OF_RANGE
    with pytest.raises(Refused) as caught:
        data.rig_profile("../x")
    assert caught.value.code is RefusalCode.BAD_NAME


def test_a_material_whose_heat_diffusivity_no_real_solid_reaches_is_refused():
    """Delta D1: low density and heat capacity with a high conductivity made the stable step 6e-13 s."""
    from simcore.core.materials import MAX_DIFFUSIVITY_M2_S, Material  # noqa: PLC0415
    from simcore.core.refusals import RefusalCode, Refused  # noqa: PLC0415

    with pytest.raises(Refused, match="diffusivity") as caught:
        Material("aerogel", 9, 0.05, 100.0, 1e4, 1.0, None, 0.0, (0, 0, 0))
    assert (caught.value.code, caught.value.field) == (RefusalCode.OUT_OF_RANGE, "conductivity_w_mk")
    ok = Material("graphite", 9, 2200.0, 700.0, 1500.0, 1.0, None, 0.0, (0, 0, 0))  # about 1e-3 m^2/s
    assert ok.diffusivity_m2_s < MAX_DIFFUSIVITY_M2_S
