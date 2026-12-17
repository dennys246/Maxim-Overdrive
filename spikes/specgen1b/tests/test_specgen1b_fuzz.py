"""Every reply gets a verdict, never a crash (build round 1, TB1, TB2; CLAUDE.md B9). Near-valid replies, after the
trust boundary reader's generator: r0, r1 and H3 objects that would pass, with up to two fields mutated to hostile
values (huge or negative integers, floats, NaN, booleans, null, text, lists), through every B arm, grammar on and off.

The test counts its own reach and fails below its floors (delta 1, TD1): r1 replies reaching step 5, step 5's faults on
an r1 plan fed back, and the causes of steps 2 and 3 it was measured to reach. Derandomized, so the counts are the
same on every run at ``EXAMPLES``.
"""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from _support import ARMS_YAML, INST
from hypothesis import HealthCheck, example, given, settings
from hypothesis import strategies as st
from specgen1b import feedback, loop
from specgen1b.arms import ARMS
from specgen1b.check import Checked, check_attempt
from specgen1b.faults import CONVERT, PLAN

HOSTILE = st.one_of(
    st.integers(-50, 350),
    st.integers(),
    st.sampled_from([10**305, -(10**305), 10**400, -(10**400), 0, 300, 301]),
    st.floats(allow_nan=True, allow_infinity=True),
    st.booleans(),
    st.none(),
    st.text(max_size=3),
    st.lists(st.integers(0, 300), max_size=4),
)
_coord = st.integers(0, 120)
EXAMPLES = 600
# Measured at the delta 1 fold (600 examples, derandomized): r1 reached step 5 58 times and step 5's faults on an r1
# plan were fed back 14 times; the causes below were each reached at least 25 times. The step 5 floor sits above the 41
# that the generator TD1 replaced reaches (random rests_on and part; build delta 2, TE4), so it alone catches that
# regression. out_of_range's causes, bad_shape at step 2, rests_on_unknown and no_primitive have unit tests of their own
# in test_specgen1b_checks.py; `domain`, reached once here, is held there, not by a floor one example deep (DR2).
MIN_R1_STEP5 = 50
MIN_R1_STEP5_FED = 10
REACHED_CAUSES = {
    f"{CONVERT}/plan_form/form",
    f"{PLAN}/plan_ref/duplicate_name",
    f"{PLAN}/plan_ref/primitive_unknown",
    f"{PLAN}/plan_ref/self_rest",
    f"{PLAN}/plan_rest/floor",
    f"{PLAN}/plan_rest/part",
}
_materials = st.sampled_from(["wood", "steel", "concrete", "glass"])


def _corner_box(at: list[int], size: list[int], part: int, material: str) -> dict[str, Any]:
    return {"part": part, "kind": "box", "at_cm": at, "size_cm": size, "material": material}


def _minmax_box(at: list[int], size: list[int], part: int, material: str) -> dict[str, Any]:
    far = [x + y for x, y in zip(at, size, strict=True)]
    return {"part": part, "kind": "box", "min_cm": at, "max_cm": far, "material": material}


def _cylinder(c: list[int], r: int, z0: int, h: int, part: int) -> dict[str, Any]:
    return {
        "part": part,
        "kind": "cylinder",
        "center_xy_cm": c,
        "radius_cm": r,
        "z_cm": [z0, z0 + h],
        "material": "wood",
    }


def _box(h3: bool) -> st.SearchStrategy[dict[str, Any]]:
    size = st.lists(st.integers(1, 80), min_size=3, max_size=3)
    at = st.lists(_coord, min_size=3, max_size=3)
    return st.builds(_corner_box if h3 else _minmax_box, at, size, st.integers(0, 3), _materials)


_cyl = st.builds(
    _cylinder,
    st.lists(st.integers(0, 150), min_size=2, max_size=2),
    st.integers(1, 60),
    _coord,
    st.integers(1, 80),
    st.integers(0, 3),
)
_functions = st.sampled_from(["seat", "leg", "top", "other"])


def _parts(draw: st.DrawFn, n: int) -> list[dict[str, Any]]:
    """n parts whose rests_on name the floor or another part by index, so a near-valid plan passes step 3 (TD1)."""
    rests = st.lists(st.one_of(st.integers(0, n - 1), st.just("floor")), min_size=1, max_size=3)
    first = {"name": "p0", "function": draw(_functions), "rests_on": ["floor"]}
    names = [draw(st.sampled_from([f"p{i}"] * 9 + ["p0"])) for i in range(1, n)]  # now and then a name taken
    rest = [{"name": names[i - 1], "function": draw(_functions), "rests_on": draw(rests)} for i in range(1, n)]
    return [first, *rest]


def _mutate(draw: st.DrawFn, r: dict[str, Any]) -> None:
    """One field set to a hostile value. An earlier mutation may have replaced a list or a mapping, so each target
    is mutated only while it still has its shape."""
    target = draw(st.sampled_from(["prim", "part", "top"]))
    prims, parts = r.get("primitives"), r.get("parts")
    if target == "prim" and isinstance(prims, list) and prims and isinstance(prims[0], dict):
        p = prims[draw(st.integers(0, len(prims) - 1))]
        k = draw(st.sampled_from([*sorted(p), "zz", "radius_cm", "z_cm"]))
        if draw(st.booleans()) and isinstance(p.get(k), list) and p[k]:
            p[k][draw(st.integers(0, len(p[k]) - 1))] = draw(HOSTILE)
        else:
            p[k] = draw(HOSTILE)
    elif target == "part" and isinstance(parts, list) and parts and isinstance(parts[0], dict):
        parts[draw(st.integers(0, len(parts) - 1))][draw(st.sampled_from(["name", "function", "rests_on", "x"]))] = (
            draw(HOSTILE)
        )
    elif target == "top":
        r[draw(st.sampled_from([*sorted(r), "zz"]))] = draw(HOSTILE)


@st.composite
def replies(draw: st.DrawFn) -> tuple[str, dict[str, Any]]:
    """An arm and its near-valid reply: each part owns a primitive, the rest name a part by index (TD1)."""
    arm = draw(st.sampled_from(["B0", "B1", "B2", "B3"]))
    n = draw(st.integers(1, 4))
    shape = st.one_of(_box(arm == "B3"), _cyl)
    prims = [draw(shape) for _ in range(n)] + draw(st.lists(shape, max_size=4))
    for i, p in enumerate(prims):
        p["part"] = i if i < n else draw(st.integers(0, n))  # n: now and then a part the plan doesn't hold
    r: dict[str, Any] = {"format": "r1", "intent": "x", "name": draw(st.sampled_from(["thing", "chair"])),
                         "parts": _parts(draw, n), "primitives": prims}  # fmt: skip
    if arm == "B0":
        r = {
            "intent": "x",
            "name": r["name"],
            "primitives": [{k: v for k, v in p.items() if k != "part"} for p in prims],
        }
    for _ in range(draw(st.integers(0, 2))):
        _mutate(draw, r)
    return arm, r


def _r1(primitive: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """A one-part B1 reply holding ``primitive``."""
    plan = [{"name": "p0", "function": "seat", "rests_on": ["floor"]}]
    return "B1", {"format": "r1", "intent": "x", "name": "thing", "parts": plan, "primitives": [primitive]}


# Each reached only now and then by literals Hypothesis mined from the code under test, which the fixed profile no
# longer draws (O193): a part that isn't a whole number, a boolean radius (TB9), a box reaching past reach_cm (300).
_RARE = (
    _r1({**_minmax_box([0, 0, 0], [10, 10, 10], 0, "wood"), "part": True}),
    _r1(_cylinder([10, 10], True, 0, 20, 0)),  # the boolean radius is the point
    _r1(_minmax_box([0, 0, 0], [301, 10, 10], 0, "wood")),
)


def test_every_reply_gets_a_verdict_and_every_fault_fed_back_has_its_sentence() -> None:
    reach: Counter[str] = Counter()

    @settings(max_examples=EXAMPLES, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck))
    @example(_RARE[0], False)
    @example(_RARE[1], False)
    @example(_RARE[2], False)
    @given(replies(), st.booleans())
    def one(ar: tuple[str, dict[str, Any]], grammar: bool) -> None:
        arm, reply = ar
        try:
            text = json.dumps(reply)
        except (ValueError, OverflowError):  # a value json can't write is no reply a model sends
            return
        a = ARMS[arm]
        c = check_attempt(text, "stop", arm=a, grammar=grammar, inst=INST, arms_yaml=ARMS_YAML)
        assert isinstance(c, Checked)
        reach[f"step5/{'r0' if arm == 'B0' else 'r1'}"] += c.step5_ran
        if c.fault is not None:
            reach[f"{c.fault.step}/{c.fault.code}/{c.fault.cause}"] += 1
        if not loop.ends(a, c, 0, INST.retries):
            message = feedback.message(loop.fed(a, c))
            reach["fed" if arm == "B0" else "fed/r1" + ("/step5" if c.step5_ran else "")] += 1
            assert "thing" not in message
            assert "chair" not in message

    one()
    # Reach floors (TD1), below the counts measured above.
    assert reach["step5/r1"] >= MIN_R1_STEP5, reach
    assert reach["fed/r1/step5"] >= MIN_R1_STEP5_FED, reach
    seen = {k for k in reach if k.startswith((f"{CONVERT}/", f"{PLAN}/"))}
    assert seen >= REACHED_CAUSES, sorted(REACHED_CAUSES - seen)
