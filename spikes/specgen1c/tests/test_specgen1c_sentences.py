"""Stage 1c's copy of stage 1b's sentences (O165): read by stage 1b's own reader, different from stage 1b's frozen
file in exactly the six sentences the prompt review showed wrong, each pinned to its text, and the two claims the copy
makes about its checks (what ``over_budget`` and ``out_of_range`` can mean here) proven on the checks themselves."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml
from _support1c import INST, box, checked, cyl, plan, r1
from specgen1b import feedback as feedback_1b
from specgen1b.faults import READ, WORLD
from specgen1b.pack import read_pack
from specgen1b.strict import FileRefused
from specgen1c import STAGE1B, feedback

from simcore.core.imagination import DEFAULT_BUDGET

CHANGED_FIXED = {
    ("plan_rest", "part"): (
        "part {part} rests on part {other}, but none of its primitives shares part of a face with part "
        "{other}; meeting only at an edge or corner is not contact."
    ),
    ("plan_rest", "floor"): (
        "part {part} rests on the floor, but none of its primitives stands at the object's lowest level, "
        "which is the floor."
    ),
    (
        "parts_overlap",
        None,
    ): "primitive {primitive} (part {part}) overlaps primitive {other_primitive} (part {other_part}).",
    ("parts_disconnected", None): (
        "primitive {primitive} (part {part}) has no chain of touching primitives down to the object's lowest level."
    ),
}
CHANGED_PLACE = {
    "out_of_range": "a value is outside its range, such as a primitive whose end is not past its start on some axis.",
    "over_budget": "the object weighs more than 500 kg, or a primitive reaches below 0 cm on some axis.",
}

PACK_4 = STAGE1B / "packs" / "pack_04.yaml"  # stage 1b's pack, for what stage 1b reads


def test_the_copy_differs_from_stage_1bs_file_in_exactly_six_sentences_each_pinned_to_its_text() -> None:
    frozen, copy = feedback_1b.load_sentences(), feedback.load_sentences_1b()
    assert {k: copy.fixed[k] for k in frozen.fixed if frozen.fixed[k] != copy.fixed[k]} == CHANGED_FIXED
    differ = {k: copy.place_codes[k] for k in frozen.place_codes if frozen.place_codes[k] != copy.place_codes[k]}
    assert differ == CHANGED_PLACE
    same_rest = replace(copy, fixed=frozen.fixed, place_codes=frozen.place_codes)
    assert same_rest == frozen  # closing, parse failure, world outcome and the code lists are stage 1b's


# --- what over_budget and out_of_range can mean once a reply reaches step 4 -----------------------------------------


def _lone(*prims: dict[str, object]) -> str:
    return r1([plan("body", ["floor"])], *prims)


def _world_fault(reply: str, code: str) -> None:
    """The reply passes pack 4's r1 schema (what a local grammar or a hosted check holds it to) and is refused at
    step 4 with this code."""
    c = checked(reply, schema=read_pack(PACK_4, INST).schemas["r1"])
    assert c.fault is not None
    assert (c.fault.step, c.fault.code) == (WORLD, code), c.fault


def test_an_object_wider_than_300_cm_reaches_step_4_and_is_refused_over_budget() -> None:
    """Extent (delta 1, S-a): step 2 bounds a primitive's high side only, so a cylinder centred on x = 0 reaches 50 cm
    below it; beside a 300 cm board the object is 350 cm across and light."""
    assert round(DEFAULT_BUDGET.max_extent_m * 100) == INST.reach_cm
    _world_fault(_lone(box([0, 0, 0], [INST.reach_cm, 10, 10], 0), cyl([0, 40], 50, [0, 10], 0, "wood")), "over_budget")


def test_only_a_reach_below_0_makes_an_object_too_wide_for_step_4() -> None:
    """The sentence's claim (delta 3): with no schema at all, a primitive whose high side passes 300 cm is refused
    before step 4, so an object wider than 300 cm there has a primitive reaching below 0."""
    c = checked(_lone(box([2, 0, 0], [INST.reach_cm + 1, 10, 10], 0)), grammar=False)
    assert c.fault is not None
    assert c.fault.step < WORLD, c.fault


def test_a_heavy_object_is_refused_over_budget_for_its_mass() -> None:
    """A solid steel block of 50 x 50 x 30 cm is 589 kg."""
    _world_fault(_lone(box([0, 0, 0], [50, 50, 30], 0, "steel")), "over_budget")


def test_the_schemas_stop_a_reply_with_more_primitives_than_the_budget_before_step_4() -> None:
    """The count, the third cause: the r1 schemas bound it at the budget. A local call decodes under the grammar
    llama.cpp compiles from them, and a hosted reply is held to them on this side (O110): step 1 refuses it."""
    pack = read_pack(PACK_4, INST)
    too_many = _lone(*(box([0, 0, z], [10, 10, z + 1], 0) for z in range(DEFAULT_BUDGET.max_primitives + 1)))
    for form in ("r1", "r1_h3"):
        assert pack.schemas[form]["properties"]["primitives"]["maxItems"] == DEFAULT_BUDGET.max_primitives
        c = checked(too_many, schema=pack.schemas[form])
        assert c.fault is not None
        assert c.fault.step == READ, c.fault


def test_a_cylinder_whose_top_is_below_its_bottom_reaches_step_4_out_of_range() -> None:
    """Delta 1 (N-e, C4): the schema bounds each value, not their order, so reversed ends reach the world's check."""
    _world_fault(_lone(cyl([30, 30], 10, [20, 5], 0)), "out_of_range")


# --- a malformed copy is refused, never a traceback (delta 1, N-f) --------------------------------------------------


def _copy_edited(tmp_path: Path, edit: Any) -> Path:
    raw = yaml.safe_load(feedback.SENTENCES_1B.read_text())
    edit(raw)
    out = tmp_path / "sentences_1b.yaml"
    out.write_text(yaml.safe_dump(raw, sort_keys=False))
    return out


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda r: r.update(spec_faults=[]), "spec_faults: a mapping is required"),
        (lambda r: r["spec_faults"].update(plan_rest="x"), "spec_faults: plan_rest: a mapping is required"),
        (lambda r: r.update(rule_faults="x"), "rule_faults: a mapping is required"),
        (lambda r: r["place_codes"].update(over_budget=5), "place_codes: each sentence must be text"),
        (lambda r: r.update(closing=3), "each sentence must be text"),
        (lambda r: r.update(world_outcome_codes=5), "world_outcome_codes is a list of codes"),
        (lambda r: r["rule_faults"].update(parts_overlap="primitive {primitive"), "isn't a format string"),
        (lambda r: r.pop("never_fed"), r"missing keys \['never_fed'\]"),
        (lambda r: r["place_codes"].pop("over_budget"), "exactly stage 1b's codes"),  # delta 2, N2-c
        (lambda r: r["place_codes"].update(new_code="x"), "exactly stage 1b's codes"),
        (lambda r: r.update(extra=1), "unknown keys"),  # the frozen reader's own check, still reached
    ],
)
def test_a_malformed_copy_is_refused(tmp_path: Path, edit: Any, match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        feedback.read_sentences_1b(_copy_edited(tmp_path, edit))
