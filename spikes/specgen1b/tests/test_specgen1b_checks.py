"""Steps 1 to 5 of stage 1b's checks (brief §4), one attempt at a time: every class, code and cause."""

from __future__ import annotations

import json
from typing import Any

import protocol
import pytest
from _support import (
    ARMS_YAML,
    INST,
    STOOL,
    STOOL_PARTS,
    arm,
    box,
    corner,
    cyl,
    part,
    r0,
    r1,
)
from specgen1b.check import PLAN_FAULT, Checked, check_attempt
from specgen1b.faults import CONVERT, PLAN, READ, RULES, WORLD


def checked(content: str, arm_name: str = "B1", finish: str | None = "stop", *, grammar: bool = True) -> Checked:
    return check_attempt(content, finish, arm=arm(arm_name), grammar=grammar, inst=INST, arms_yaml=ARMS_YAML)


def fault_of(c: Checked) -> tuple[int, str, str | None, dict[str, int]] | None:
    f = c.fault
    return None if f is None else (f.step, f.code, f.cause, f.at)


# --- step 1: read -----------------------------------------------------------------------------------------------


def test_a_truncated_reply_is_the_class_truncated_and_carries_no_fault() -> None:
    c = checked(r1(STOOL_PARTS, *STOOL), finish="length")
    assert (c.klass, c.fault, c.m1_pass) == (protocol.TRUNCATED, None, False)


def test_a_reply_that_does_not_parse_is_a_parse_failure_with_its_own_fault() -> None:
    c = checked('{"format": "r1", "intent":')
    assert c.klass == protocol.PARSE_FAILURE
    assert fault_of(c) == (READ, "parse_failure", None, {})


def test_an_unconstrained_reply_is_parsed_as_stage_1s_a0() -> None:
    fenced = "Here it is:\n```json\n" + r1(STOOL_PARTS, *STOOL) + "\n```"
    unconstrained = checked(fenced, grammar=False)
    assert (unconstrained.m1_pass, unconstrained.fault) == (True, None)
    assert checked(fenced, grammar=True).klass == protocol.PARSE_FAILURE


# --- step 2: convert ----------------------------------------------------------------------------------------------


def test_corner_plus_size_converts_exactly_to_min_and_max() -> None:
    c = checked(r1([part("block", ["floor"])], corner([10, 0, 0], [20, 30, 40], 0)), "B3")
    assert c.spec is not None
    assert c.spec["primitives"] == [
        {"kind": "box", "material": "wood", "min_m": [0.1, 0.0, 0.0], "max_m": [0.3, 0.3, 0.4]}
    ]
    assert c.klass == protocol.ACCEPTED


@pytest.mark.parametrize(
    ("prim", "arm_name"),
    [
        (corner([250, 0, 0], [51, 10, 10], 0), "B3"),  # at + size = 301: the grammar can't bound a sum (W5)
        (cyl([290, 50], 11, [0, 10], part=0), "B1"),  # a cylinder's centre plus its radius (D11)
        (cyl([290, 50], 11, [0, 10]), "B0"),  # B0 too (owner, 2026-11-30, O101)
        (box([0, 0, 0], [10, 10, 301]), "B0"),  # past the grammar: only C2, unconstrained, could write it
    ],
)
def test_any_primitive_reaching_past_300_cm_is_out_of_range_with_its_index(prim: dict, arm_name: str) -> None:
    stand = box([0, 0, 0], [10, 10, 10], part=0 if "part" in prim else None)
    reply = r1([part("block", ["floor"])], stand, prim) if "part" in prim else r0(stand, prim)
    c = checked(reply, arm_name, grammar=False)
    assert c.klass == protocol.REFUSED
    assert fault_of(c) == (CONVERT, "out_of_range", "reach", {"primitive": 1})


def test_stage_1s_protocol_still_accepts_what_step_2_now_refuses() -> None:
    # The A3 rerun keeps stage 1's protocol exactly (brief §6): its 300 to 349 cm window stays open.
    # A lone cylinder reaching 301 cm: 22 cm across, so within place's 3 m extent, and inside the 4 m scene.
    reply = r0(cyl([290, 50], 11, [0, 30]))
    verdict, _ = protocol.classify(reply, "stop", "A3", ARMS_YAML)
    assert verdict.m1_pass
    assert fault_of(checked(reply, "B0")) == (CONVERT, "out_of_range", "reach", {"primitive": 0})


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d.pop("format"),
        lambda d: d.update(format="r0"),
        lambda d: d.pop("parts"),
        lambda d: d.update(parts=[]),
        lambda d: d["parts"][0].update(extra=1),
        lambda d: d["parts"][0].update(function="lamp"),
        lambda d: d["parts"][0].update(rests_on=[]),
        lambda d: d["parts"][0].update(rests_on=["ground"]),
        lambda d: d["parts"][0].update(rests_on=[True]),
        lambda d: d["parts"][0].update(name=7),
        lambda d: d["primitives"][0].pop("part"),
        lambda d: d["primitives"][0].update(part="0"),
        lambda d: d.update(primitives="none"),
    ],
)
def test_an_r1_plan_outside_r1s_form_is_plan_form_naming_no_index(mutate: object) -> None:
    d = json.loads(r1(STOOL_PARTS, *STOOL))
    mutate(d)  # type: ignore[operator]
    c = checked(json.dumps(d), grammar=False)
    assert fault_of(c) == (CONVERT, "plan_form", "form", {})  # this loop's own code, never a RefusalCode (BB4)


def test_an_r0_reply_in_an_r1_arm_is_plan_form_and_an_r1_reply_in_b0_is_refused_by_place() -> None:
    assert fault_of(checked(r0(*[box([0, 0, 0], [10, 10, 10])]), "B1")) == (CONVERT, "plan_form", "form", {})
    c = checked(r1(STOOL_PARTS, *STOOL), "B0")
    assert (c.klass, c.fault and c.fault.code) == (protocol.REFUSED, "unknown_field")


# --- step 3: the plan -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("parts", "owners", "want"),
    [
        ([part("a", ["floor"]), part("b", [2])], [0, 1], ("rests_on_unknown", {"part": 1})),
        ([part("a", ["floor"]), part("b", [0])], [0, 2], ("primitive_unknown", {"primitive": 1})),
        ([part("a", ["floor"]), part("a", [0])], [0, 1], ("duplicate_name", {"part": 1, "other": 0})),
        ([part("a", ["floor"]), part("b", [1])], [0, 1], ("self_rest", {"part": 1})),
        ([part("a", ["floor"]), part("b", [0]), part("c", [0])], [0, 1], ("no_primitive", {"part": 2})),
        # Two causes at once: the brief's order decides which one is reported.
        ([part("a", ["floor"]), part("a", [1])], [0, 1], ("duplicate_name", {"part": 1, "other": 0})),
        ([part("a", [5]), part("a", [1])], [0, 9], ("rests_on_unknown", {"part": 0})),
    ],
)
def test_plan_ref_reports_the_first_cause_in_the_briefs_order(parts: list, owners: list, want: tuple) -> None:
    prims = [box([0, 0, 0], [10, 10, 10], part=owners[0]), box([0, 0, 10], [10, 10, 20], part=owners[1])]
    c = checked(r1(parts, *prims))
    assert c.klass == PLAN_FAULT
    assert fault_of(c) == (PLAN, "plan_ref", *want)


def test_plan_rest_holds_a_part_to_what_it_says_it_rests_on() -> None:
    floating = [box([0, 0, 0], [10, 10, 10], part=0), box([0, 0, 11], [10, 10, 20], part=1)]
    assert fault_of(checked(r1([part("a", ["floor"]), part("b", [0])], *floating))) == (
        PLAN,
        "plan_rest",
        "part",
        {"part": 1, "other": 0},
    )
    stacked = [box([0, 0, 0], [10, 10, 10], part=0), box([0, 0, 10], [10, 10, 20], part=1)]
    assert fault_of(checked(r1([part("a", ["floor"]), part("b", ["floor"])], *stacked))) == (
        PLAN,
        "plan_rest",
        "floor",
        {"part": 1},
    )
    assert checked(r1([part("a", ["floor"]), part("b", [0])], *stacked)).fault is None


def test_floor_means_the_spec_s_base_not_z_0() -> None:
    raised = [box([0, 0, 20], [10, 10, 30], part=0), box([0, 0, 30], [10, 10, 40], part=1)]
    c = checked(r1([part("a", ["floor"]), part("b", [0])], *raised))
    assert c.fault is None  # part 0 is the base (subcell_solids.md §8.4), though it floats 20 cm up
    assert c.m1_pass


def test_a_part_rests_on_another_through_any_of_its_primitives_and_through_overlap() -> None:
    prims = [
        box([0, 0, 0], [10, 10, 10], part=0),
        box([50, 0, 0], [60, 10, 10], part=1),  # part 1's first primitive is far off
        box([0, 0, 5], [10, 10, 20], part=1),  # its second overlaps part 0: joined, and step 5's to report
    ]
    c = checked(r1([part("a", ["floor"]), part("b", [0, "floor"])], *prims), "B2")
    assert c.fault is None
    assert [(f.code, f.at) for f in c.rule_faults] == [
        ("parts_overlap", {"primitive": 0, "other_primitive": 2, "part": 0, "other_part": 1})
    ]


def test_plan_rest_waits_for_step_4_when_the_geometry_does_not_build() -> None:
    inverted = [box([0, 0, 0], [10, 10, 10], part=0), box([0, 0, 30], [10, 10, 20], part=1)]  # max below min
    c = checked(r1([part("a", ["floor"]), part("b", [0])], *inverted))
    assert (c.klass, fault_of(c)) == (protocol.REFUSED, (WORLD, "out_of_range", None, {}))


# --- step 4: the world --------------------------------------------------------------------------------------------


def test_steps_4_codes_carry_stage_1s_agent_text() -> None:
    heavy = r1([part("block", ["floor"])], box([0, 0, 0], [100, 100, 100], "concrete", part=0))
    c = checked(heavy)
    assert c.fault is not None
    assert (c.klass, c.fault.step, c.fault.code, c.fault.agent_text) == (
        protocol.REFUSED,
        WORLD,
        "over_budget",
        "over_budget",
    )


def test_outside_the_world_is_a_world_outcome() -> None:
    # Only an unconstrained reply can reach it once step 2 holds every point under 300 cm: a negative coordinate.
    c = checked(r1([part("block", ["floor"])], box([-60, 0, 0], [10, 10, 10], part=0)), grammar=False)
    assert (c.klass, c.fault and c.fault.code) == (protocol.OUTSIDE, "outside_extent")


def test_too_small_passes_m1_and_still_meets_step_5() -> None:
    thin = r1(
        [part("plate", ["floor"]), part("lid", [0])],
        box([0, 0, 0], [100, 100, 1], part=0),
        box([0, 0, 0], [100, 100, 1], part=1),  # the same thin plate twice: overlap
    )
    c = checked(thin, "B2")
    assert (c.klass, c.verdict and c.verdict.code, c.m1_pass, c.step5_ran) == (
        protocol.REFUSED,
        "too_small",
        True,
        True,
    )
    assert [f.code for f in c.rule_faults] == ["parts_overlap"]


# --- step 5: the upcoming spec rules --------------------------------------------------------------------------------


def test_step_5_reports_every_fault_with_primitive_and_plan_indices() -> None:
    prims = [
        box([0, 0, 0], [10, 10, 10], part=0),
        box([5, 0, 0], [15, 10, 10], part=0),  # overlaps primitive 0, inside one plan part
        box([0, 0, 12], [10, 10, 20], part=1),  # floats 2 cm above
    ]
    c = checked(r1([part("a", ["floor"]), part("b", ["floor"])], *prims), "B2", grammar=True)
    # plan_rest catches part 1 first: its rests_on says floor, and it isn't in the base.
    assert fault_of(c) == (PLAN, "plan_rest", "floor", {"part": 1})
    c = checked(r0(*[{k: v for k, v in p.items() if k != "part"} for p in prims]), "B0")
    assert [(f.step, f.code, f.at) for f in c.rule_faults] == [
        (RULES, "parts_overlap", {"primitive": 0, "other_primitive": 1}),
        (RULES, "parts_disconnected", {"primitive": 2}),
    ]
    assert c.m1_pass  # step 5 decides no M1 verdict


def test_the_diagnostics_count_components_and_read_the_centre_of_mass() -> None:
    apart = r0(box([0, 0, 0], [10, 10, 50]), box([40, 0, 0], [50, 10, 50]))  # two posts, each on the floor
    c = checked(apart, "B0")
    assert c.diagnostics is not None
    assert (c.diagnostics.components, c.diagnostics.com_over_base, c.rule_faults) == (2, True, ())
    leaning = r0(box([0, 0, 0], [10, 10, 10]), box([0, 0, 10], [100, 10, 12], "steel"))  # a steel arm off one post
    c = checked(leaning, "B0")
    assert c.diagnostics is not None
    assert (c.diagnostics.components, c.diagnostics.com_over_base) == (1, False)


# --- build round 1's folds ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("grammar", [True, False])
def test_an_integer_past_pythons_digit_limit_is_a_parse_failure_not_a_crash(grammar: bool) -> None:
    # TB1: json.loads raises a plain ValueError past 4,300 digits; stage 1's parse caught only JSONDecodeError.
    huge = '{"intent": "x", "name": "slab", "primitives": [{"kind": "box", "min_cm": [' + "9" * 5000 + ", 0, 0]}]}"
    c = checked(huge, "B0", grammar=grammar)
    assert fault_of(c) == (READ, "parse_failure", None, {})


@pytest.mark.parametrize(
    "prim",
    [
        box([-(10**400), 0, 0], [10, 10, 10]),  # the minimum side, which the reach check never read
        cyl([20, 20], 10, [-(10**400), 10]),  # a cylinder's bottom
        {"kind": "cylinder", "center_xy_cm": [0.5, 20], "radius_cm": 10**400, "z_cm": [0, 10], "material": "wood"},
        box([0, 0, 0], [10, 10, 10_001]),  # just past the 100 m domain (instrument.yaml, coordinate_limit_um)
        box([-10_001, 0, 0], [10, 10, 10]),
    ],
)
def test_a_value_beyond_the_coordinate_domain_is_out_of_range_before_anything_converts_it(prim: dict) -> None:
    # TB1: v / 100 overflowed a float on such a value; now step 2 refuses it at its primitive, in any arm.
    c = checked(r0(box([0, 0, 0], [10, 10, 10]), prim), "B0", grammar=False)
    assert fault_of(c) == (CONVERT, "out_of_range", "domain", {"primitive": 1})


@pytest.mark.parametrize(
    ("prim", "cause"),
    [
        (box([0, 0, 0], [10, 10, 10_000]), "reach"),  # TD4, XD4: at the domain's edge, the reach check's
        (cyl([20, 20], 20, [200, 301]), "reach"),  # X17: a cylinder's top past 300 cm
        (cyl([20, 20], 20, [0, 10_000]), "reach"),
    ],
)
def test_a_value_inside_the_domain_but_past_the_reach_gets_the_reach_sentence(prim: dict[str, Any], cause: str) -> None:
    c = checked(r0(prim), "B0", grammar=False)
    assert fault_of(c) == (CONVERT, "out_of_range", cause, {"primitive": 0})


def test_a_far_minimum_inside_the_domain_reaches_place() -> None:
    c = checked(r0(box([-10_000, 0, 0], [10, 10, 10])), "B0", grammar=False)
    assert c.fault is not None
    assert (c.fault.step, c.fault.code) == (WORLD, "outside_extent")  # not step 2's domain sentence


@pytest.mark.parametrize(
    "prim",
    [box([200, 0, 0], [300, 20, 20]), cyl([280, 20], 20, [0, 20]), cyl([20, 20], 20, [200, 300])],
)
def test_a_primitive_reaching_exactly_300_cm_passes_step_2(prim: dict) -> None:
    c = checked(r0(prim), "B0")  # X7: the grammar allows 300, so step 2 must too
    assert c.fault is None or c.fault.step != CONVERT


def test_a_boolean_radius_is_not_whole_centimetres() -> None:
    c = checked(
        # A centre at 300: read as a radius of 1, step 2 would refuse it as reaching 301 cm; it reaches place instead.
        r0({"kind": "cylinder", "center_xy_cm": [300, 20], "radius_cm": True, "z_cm": [0, 10], "material": "wood"}),
        "B0",
    )
    assert c.fault is not None
    assert c.fault.step == WORLD  # TB9: not read as a radius of 1 by step 2; place refuses it


def test_step_5_faults_name_each_primitives_own_part() -> None:
    # X3: primitives 1 and 2 overlap, in parts 2 and 0, so no index coincides with its part.
    parts = [part("base", ["floor"]), part("post", [0]), part("cap", [1])]
    prims = [
        box([0, 0, 0], [40, 40, 10], part=0),
        box([10, 10, 25], [30, 30, 40], part=2),
        box([10, 10, 10], [30, 30, 30], part=1),
    ]
    c = checked(r1(parts, *prims), "B2")
    assert c.fault is None
    assert [(f.code, f.at) for f in c.rule_faults] == [
        ("parts_overlap", {"primitive": 1, "other_primitive": 2, "part": 2, "other_part": 1})
    ]
