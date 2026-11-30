"""Every reply gets a verdict, never a crash (build round 1, TB1, TB2; CLAUDE.md B9). Near-valid replies, after the
trust boundary reader's generator: r0, r1 and H3 objects that would pass, with up to two fields mutated to hostile
values (huge or negative integers, floats, NaN, booleans, null, text, lists), through every B arm, grammar on and off.

Measured at the build (round 1 fold, 4,000 examples): the examples reach every step, step 5 included, and every step 4
code place returns on them; the counts are in the fold's commit message.
"""

from __future__ import annotations

import json
from typing import Any

from _support import ARMS_YAML, INST
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from specgen1b import feedback, loop
from specgen1b.arms import ARMS
from specgen1b.check import Checked, check_attempt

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
_part = st.builds(
    lambda n, f, r: {"name": n, "function": f, "rests_on": r},
    st.sampled_from(["a", "b", "c", "d"]), st.sampled_from(["seat", "leg", "top", "other"]),
    st.lists(st.one_of(st.integers(0, 3), st.just("floor")), min_size=1, max_size=3),
)  # fmt: skip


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
    form = draw(st.sampled_from(["r0", "r1", "h3"]))
    prims = draw(st.lists(st.one_of(_box(form == "h3"), _cyl), min_size=1, max_size=8))
    r: dict[str, Any] = {"format": "r1", "intent": "x", "name": draw(st.sampled_from(["thing", "chair"])),
                         "parts": draw(st.lists(_part, min_size=1, max_size=4)), "primitives": prims}  # fmt: skip
    if form == "r0":
        r = {
            "intent": "x",
            "name": r["name"],
            "primitives": [{k: v for k, v in p.items() if k != "part"} for p in prims],
        }
    for _ in range(draw(st.integers(0, 2))):
        _mutate(draw, r)
    return form, r


ARM_OF = {"r0": "B0", "r1": "B2", "h3": "B3"}


@settings(max_examples=600, deadline=None, suppress_health_check=list(HealthCheck))
@given(replies(), st.booleans())
def test_every_reply_gets_a_verdict_and_every_fault_fed_back_has_its_sentence(
    fr: tuple[str, dict[str, Any]], grammar: bool
) -> None:
    form, reply = fr
    try:
        text = json.dumps(reply)
    except (ValueError, OverflowError):  # a value json can't write is no reply a model sends
        return
    a = ARMS[ARM_OF[form]]
    c = check_attempt(text, "stop", arm=a, grammar=grammar, inst=INST, arms_yaml=ARMS_YAML)
    assert isinstance(c, Checked)
    if not loop.ends(a, c, 0, INST.retries):
        message = feedback.message(loop.fed(a, c))
        assert "thing" not in message
        assert "chair" not in message
