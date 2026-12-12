"""Stage 1c's copy of stage 1b's sentences (O165): read by stage 1b's own reader, different from stage 1b's frozen
file in exactly the six sentences the prompt review showed wrong, and the one claim the copy adds (``over_budget`` is
the object's mass) proven on the checks themselves."""

from __future__ import annotations

from dataclasses import replace

from _support1c import INST, box, checked, plan, r1
from specgen1b import feedback as feedback_1b
from specgen1b.faults import READ, WORLD
from specgen1b.pack import read_pack
from specgen1c import feedback
from specgen1c.parts import PACK_4

from simcore.core.imagination import DEFAULT_BUDGET

CHANGED_FIXED = {
    ("plan_rest", "part"),
    ("plan_rest", "floor"),
    ("parts_overlap", None),
    ("parts_disconnected", None),
}
CHANGED_PLACE = {"out_of_range", "over_budget"}


def test_the_copy_differs_from_stage_1bs_file_in_exactly_the_six_corrected_sentences() -> None:
    frozen, copy = feedback_1b.load_sentences(), feedback.load_sentences_1b()
    assert {k for k in frozen.fixed if frozen.fixed[k] != copy.fixed[k]} == CHANGED_FIXED
    assert {k for k in frozen.place_codes if frozen.place_codes[k] != copy.place_codes[k]} == CHANGED_PLACE
    same_rest = replace(copy, fixed=frozen.fixed, place_codes=frozen.place_codes)
    assert same_rest == frozen  # closing, parse failure, world outcome and the code lists are stage 1b's


def test_the_overlap_sentence_states_no_rule_and_plan_rest_names_edge_contact() -> None:
    """A8: the overlap sentence is one pair's fact; the rule is stated once, in the pack."""
    copy = feedback.load_sentences_1b()
    assert "never overlap" not in copy.fixed[("parts_overlap", None)]
    assert "edge or corner" in copy.fixed[("plan_rest", "part")]


# --- over_budget is the object's mass: the other two causes never reach step 4 ----------------------------------------

CM = 100  # metres to whole centimetres


def _lone(*prims: dict[str, object]) -> str:
    return r1([plan("body", ["floor"])], *prims)


def test_an_object_as_wide_as_the_world_allows_is_not_over_budget() -> None:
    """Extent: every coordinate passes step 2 only inside 0 to 300 cm, so no object that reaches step 4 is wider than
    the budget's extent; one exactly that wide, and light, passes M1."""
    side = round(DEFAULT_BUDGET.max_extent_m * CM)
    assert side == INST.reach_cm
    frame = _lone(
        box([0, 0, 0], [side, 10, 10], 0), box([0, 10, 0], [10, side, 10], 0), box([0, 0, 10], [10, 10, side], 0)
    )
    assert checked(frame).m1_pass


def test_the_schemas_stop_a_reply_past_the_extent_or_the_primitive_limit_before_step_4() -> None:
    """Primitives and coordinates: the r1 schemas bound both at the budget. A local call decodes under the grammar
    llama.cpp compiles from them, and a hosted reply is held to them on this side (O110): step 1 refuses it."""
    pack = read_pack(PACK_4, INST)
    for form in ("r1", "r1_h3"):
        prims = pack.schemas[form]["properties"]["primitives"]
        assert prims["maxItems"] == DEFAULT_BUDGET.max_primitives
        for kind in prims["items"]["anyOf"]:
            coords = [v for k, v in kind["properties"].items() if k.endswith("_cm") and v.get("type") == "array"]
            assert all(c["items"]["maximum"] == INST.reach_cm for c in coords)
    past = _lone(box([0, 0, 0], [INST.reach_cm + 1, 10, 10], 0))
    too_many = _lone(*(box([0, 0, z], [10, 10, z + 1], 0) for z in range(DEFAULT_BUDGET.max_primitives + 1)))
    for reply in (past, too_many):
        c = checked(reply, schema=pack.schemas["r1"])
        assert c.fault is not None
        assert c.fault.step == READ, c.fault
    unconstrained = checked(past, grammar=False)  # and with no schema at all, step 2 refuses the reach
    assert unconstrained.fault is not None
    assert unconstrained.fault.step < WORLD


def test_a_heavy_object_is_refused_over_budget_for_its_mass() -> None:
    """The one cause left: a solid steel block of 50 x 50 x 30 cm is 589 kg."""
    c = checked(_lone(box([0, 0, 0], [50, 50, 30], 0, "steel")), grammar=False)
    assert c.fault is not None
    assert (c.fault.step, c.fault.code) == (WORLD, "over_budget")
    assert c.fault.agent_text == "over_budget"  # no field: the mass branch, not the primitive count's
