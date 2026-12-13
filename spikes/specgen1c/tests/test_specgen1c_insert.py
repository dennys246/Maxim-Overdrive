"""The list's insertion into an ``r1p`` reply, read as step 1 reads it (build round 1: Executor SF-1, Trust S2,
Architecture SF-1), in B3's form, and a property test that every parts list gets a verdict, counting its own reach."""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Callable
from typing import Any

import protocol
from _support1c import B2, INST, STOOL_LIST, STOOL_PRIMS, checked, listed, parts_text, r1, r1p
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from specgen1b import loop
from specgen1b.arms import ARMS
from specgen1b.faults import Fault
from specgen1b.pack import read_pack
from specgen1b.reply import PLAN_FORM
from specgen1c import STAGE1B, listcheck, view
from specgen1c.parts import MAX_PARTS, MAX_PRIMITIVES, PartsList, check_list, insert, plan_parts

STOOL = check_list(parts_text(*STOOL_LIST), "stop")
C2 = ARMS["C2"]  # the hosted arm: B2's form, its schema held on this side (O110)
PACK_4 = STAGE1B / "packs" / "pack_04.yaml"  # stage 1b's pack, for what stage 1b reads
HOSTED_SCHEMA = read_pack(PACK_4, INST).schema(C2)
FENCED = "Here it is:\n```json\n" + r1p(*STOOL_PRIMS) + "\n```"


def _stool() -> PartsList:
    assert isinstance(STOOL, PartsList)
    return STOOL


def test_a_fenced_reply_read_without_a_grammar_is_inserted_and_passes_m1() -> None:
    """Step 1 reads a reply without a grammar as A0 (the first object after fences), so insert does too."""
    inserted = insert(FENCED, _stool(), grammar=False)
    assert json.loads(inserted)["parts"] == plan_parts(_stool())
    c = checked(inserted, grammar=False)
    assert c.m1_pass
    assert loop.passes(B2, c)
    hosted = checked(inserted, C2, grammar=False, schema=HOSTED_SCHEMA)
    assert hosted.m1_pass
    # under a grammar the whole reply is the object: the fenced text doesn't parse, and is left for step 1 to refuse
    assert insert(FENCED, _stool(), grammar=True) == FENCED
    assert checked(FENCED).klass == protocol.PARSE_FAILURE


_REPEATS: list[Callable[[str], str]] = [
    lambda t: t.replace('"format": "r1p",', '"format": "r1p", "format": "r1p",'),
    lambda t: t.replace('"material": "wood"}', '"material": "steel", "material": "wood"}', 1),
]


def test_a_repeated_key_in_an_r1p_reply_reaches_step_1s_repeat_refusal() -> None:
    """O110: a hosted whole-reply object that repeats a key is a parse failure; insert never rewrites it away."""
    clean = insert(r1p(*STOOL_PRIMS), _stool(), grammar=True)
    assert checked(clean, C2, schema=HOSTED_SCHEMA).m1_pass  # the hosted schema takes the inserted stool
    for repeat in _REPEATS:
        text = repeat(r1p(*STOOL_PRIMS))
        assert text != r1p(*STOOL_PRIMS)
        assert insert(text, _stool(), grammar=True) == text
        c = checked(insert(text, _stool(), grammar=True), C2, schema=HOSTED_SCHEMA)
        assert c.klass == protocol.PARSE_FAILURE
        assert not c.m1_pass


def test_without_a_grammar_a_repeat_is_read_as_step_1_reads_an_r1_with_it() -> None:
    """Step 1 checks repeats only in a whole-reply object; under A0 the inserted reply gets r1's own verdict."""
    plan = plan_parts(_stool())
    for repeat in _REPEATS[1:]:
        as_r1 = repeat(r1(plan, *STOOL_PRIMS))
        inserted = insert(repeat(r1p(*STOOL_PRIMS)), _stool(), grammar=False)
        got = checked(inserted, C2, grammar=False, schema=HOSTED_SCHEMA)
        want = checked(as_r1, C2, grammar=False, schema=HOSTED_SCHEMA)
        assert (got.klass, got.m1_pass) == (want.klass, want.m1_pass)


def test_an_r1p_reply_missing_a_key_is_judged_as_r1_judges_it_not_as_a_plan_fault() -> None:
    """Executor NIT 4: a missing ``intent`` is the form's fault, so the list is inserted and r1's checks see it."""
    no_intent = json.dumps({"format": "r1p", "name": "thing", "primitives": STOOL_PRIMS})
    inserted = json.loads(insert(no_intent, _stool(), grammar=False))
    assert list(inserted) == ["format", "name", "parts", "primitives"]
    as_r1 = json.dumps({"format": "r1", "name": "thing", "parts": plan_parts(_stool()), "primitives": STOOL_PRIMS})
    got, want = checked(json.dumps(inserted), grammar=False), checked(as_r1, grammar=False)
    assert (got.klass, got.fault) == (want.klass, want.fault)
    assert got.fault is None or got.fault.code != PLAN_FORM
    hosted = checked(json.dumps(inserted), C2, grammar=False, schema=HOSTED_SCHEMA)
    assert hosted.klass == protocol.PARSE_FAILURE  # the hosted schema requires intent, as it does of r1


def test_an_r1p_reply_with_parts_of_its_own_loses_them() -> None:
    own = json.loads(r1p(*STOOL_PRIMS))
    own["parts"] = [{"name": "x", "function": "other", "rests_on": ["floor"]}]
    inserted = json.loads(insert(json.dumps(own), _stool(), grammar=True))
    assert "parts" not in inserted
    c = checked(json.dumps(inserted))
    assert c.fault is not None
    assert c.fault.code == PLAN_FORM


# --- B3's form: H3 boxes, corner and size (the baseline the later steps call) -----------------------------------------


def _h3(at: list[int], size: list[int], part: int) -> dict[str, Any]:
    return {"part": part, "kind": "box", "at_cm": at, "size_cm": size, "material": "wood"}


def test_the_stool_in_b3s_form_inserts_passes_and_reads_as_in_b2s() -> None:
    b3 = ARMS["B3"]
    prims = [_h3([0, 0, 30], [40, 40, 4], 0), _h3([0, 0, 0], [4, 40, 30], 1), _h3([36, 0, 0], [4, 40, 30], 1)]
    c = checked(insert(r1p(*prims), _stool(), grammar=True), b3)
    assert c.m1_pass
    assert listcheck.passes(b3, c, listcheck.list_faults(_stool(), c))
    b2 = checked(insert(r1p(*STOOL_PRIMS), _stool(), grammar=True))
    assert c.converted is not None
    assert b2.converted is not None
    tol = INST.contact_tolerance_um
    assert view.render(view.VIEW_1, c.converted, tol=tol, listed=_stool()) == view.render(
        view.VIEW_1, b2.converted, tol=tol, listed=_stool()
    )


# --- every list gets a verdict (B9), and the property's reach is counted ---------------------------------------------

EXAMPLES = 600
# Measured at the build round 1 fold (600 examples, derandomized, the same on every run): pass 157, parts_read/form
# 63, duplicate_name 37, floor_name 61, on_unknown 55, on_self 52, no_chain 57, parts_budget/parts 46 and
# parts_budget/primitives 72. Each floor sits about a third below its count, so a generator that stops reaching a
# verdict fails here.
REACH_FLOORS = {
    "pass": 100,
    "parts_read/form": 40,
    "parts_ref/duplicate_name": 25,
    "parts_ref/floor_name": 40,
    "parts_ref/on_unknown": 35,
    "parts_ref/on_self": 35,
    "parts_ref/no_chain": 35,
    "parts_budget/parts": 30,
    "parts_budget/primitives": 45,
}
_HOSTILE = st.one_of(
    st.sampled_from(["Seat", "seat\n", "", "floor", "a" * 9]), st.integers(-1, 9), st.none(), st.booleans()
)


FLAWS = ("none", "none", "none", "duplicate", "floor", "unknown", "self", "cycle", "hostile")


def _flaw(draw: st.DrawFn, parts: list[dict[str, Any]]) -> None:
    """One flaw, or none, at a drawn part: a name taken, a part named floor, an unknown target, a part on itself, two
    parts on each other and nothing else (no chain), or one field set to a hostile value."""
    flaw, n = draw(st.sampled_from(FLAWS)), len(parts)
    k = draw(st.integers(0, n - 1))
    if flaw == "duplicate" and n > 1:
        parts[k]["name"] = parts[(k + 1) % n]["name"]
    elif flaw == "floor":
        parts[k]["name"] = "floor"
    elif flaw == "unknown":
        parts[k]["on"] = ["zz"]
    elif flaw == "self":
        parts[k]["on"] = [parts[k]["name"]]
    elif flaw == "cycle" and 0 < k < n - 1:
        parts[k]["on"], parts[k + 1]["on"] = [parts[k + 1]["name"]], [parts[k]["name"]]
    elif flaw == "hostile":
        parts[k][draw(st.sampled_from(["name", "count", "on", "source"]))] = draw(_HOSTILE)


@st.composite
def lists(draw: st.DrawFn) -> str:
    """A parts list whose parts rest on earlier ones, so it passes unless it is too long, its counts sum past the
    budget, or it carries a flaw (``_flaw``)."""
    n = draw(st.integers(13, 16)) if draw(st.integers(0, 3)) == 0 else draw(st.integers(1, 12))
    count = draw(
        st.sampled_from([st.integers(1, 2), st.integers(4, 8)])
    )  # small counts pass the budget, large break it
    parts = [listed("p0", ["floor"], draw(count))]
    for i in range(1, n):
        below = st.sampled_from([f"p{j}" for j in range(i)])
        on = [draw(below) for _ in range(draw(st.integers(1, 2)))]
        parts.append(listed(f"p{i}", on, draw(count)))
    _flaw(draw, parts)
    return parts_text(*parts)


def test_every_parts_list_gets_a_verdict_and_a_pass_keeps_the_briefs_bounds() -> None:
    reach: Counter[str] = Counter()

    @settings(max_examples=EXAMPLES, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck))
    @given(lists())
    def one(text: str) -> None:
        found = check_list(text, "stop")
        if isinstance(found, Fault):
            reach[f"{found.code}/{found.cause}"] += 1
            return
        reach["pass"] += 1
        names = found.names()
        assert len(set(names)) == len(names) <= MAX_PARTS
        assert "floor" not in names
        assert sum(p.count for p in found.parts) <= MAX_PRIMITIVES
        for part in plan_parts(found):
            assert all(r == "floor" or 0 <= r < len(names) for r in part["rests_on"])

    one()
    below = {k: (reach[k], floor) for k, floor in REACH_FLOORS.items() if reach[k] < floor}
    assert not below, (below, dict(reach))


_JSON = st.recursive(
    st.none() | st.booleans() | st.integers() | st.floats() | st.text(max_size=8),
    lambda inner: st.lists(inner, max_size=4) | st.dictionaries(st.text(max_size=8), inner, max_size=4),
    max_leaves=12,
)


_R1P = st.dictionaries(st.text(max_size=8), _JSON, max_size=4).map(
    lambda d: json.dumps({**{k: v for k, v in d.items() if k != "parts"}, "format": "r1p"})
)
# Measured: 95 of 600 examples are r1p replies (Hypothesis doesn't draw one_of's arms evenly); the floor sits a third
# below, as REACH_FLOORS' do, so a generator that stops reaching insert's r1p path goes red.
R1P_FLOOR = 63


def test_any_text_or_json_gets_a_list_verdict_and_insert_never_raises() -> None:
    """B9 over the whole input space, not only well-formed lists: arbitrary text and arbitrary JSON values (as a whole
    reply and as one part) each get a verdict, never a traceback, and ``insert`` takes them in both modes. An
    arbitrary ``r1p`` reply without its own parts always gets the list, in both modes."""
    reach: Counter[str] = Counter()

    @settings(max_examples=EXAMPLES, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck))
    @given(
        st.one_of(
            st.text(),
            _JSON.map(json.dumps),
            _JSON.map(lambda v: json.dumps({"parts": [v]})),
            _R1P,
        )
    )
    def one(text: str) -> None:
        found = check_list(text, "stop")
        reach["pass" if not isinstance(found, Fault) else f"{found.code}/{found.cause}"] += 1
        is_r1p = text.startswith("{") and json.loads(text).get("format") == "r1p"
        for grammar in (True, False):
            inserted = insert(text, _stool(), grammar=grammar)
            assert isinstance(inserted, str)
            if is_r1p:
                assert "parts" in json.loads(inserted)
        reach["r1p"] += is_r1p

    one()
    assert reach["parts_read/form"] >= EXAMPLES // 2, dict(reach)
    assert reach["r1p"] >= R1P_FLOOR, dict(reach)


def test_an_r1p_reply_with_an_extra_key_keeps_it_for_r1s_checks() -> None:
    extra = json.loads(r1p(*STOOL_PRIMS))
    extra["note"] = "x"
    inserted = insert(json.dumps(extra), _stool(), grammar=True)
    assert json.loads(inserted)["note"] == "x"
    assert checked(inserted, C2, schema=HOSTED_SCHEMA).klass == protocol.PARSE_FAILURE
