"""Pack 5 and stage 1c's call texts (O165): pack 5 read by stage 1b's own reader, ``texts_05.yaml`` held to it, the
messages each call sends, and the prompt review's text findings pinned so a later edit can't bring them back."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from _support1c import INST, checked
from specgen1b.arms import ARMS
from specgen1b.pack import read_pack
from specgen1b.reply import breaks_schema
from specgen1b.strict import FileRefused
from specgen1c import listcheck, texts
from specgen1c.parts import PACK_4, PartsList, check_list, insert

B3 = ARMS["B3"]
PACK = read_pack(texts.PACK_5, INST)
TEXTS = texts.read_texts(texts.TEXTS_5, PACK)


# --- pack 5 ---------------------------------------------------------------------------------------------------------


def test_pack_5_reads_under_stage_1bs_reader_with_pack_4s_schemas_and_examples() -> None:
    pack_4 = read_pack(PACK_4, INST)
    assert PACK.number == 5
    assert PACK.schemas == pack_4.schemas
    assert PACK.examples == pack_4.examples


@pytest.mark.parametrize(
    "gone",
    [
        "scaled down",  # A1, C3: the clause that shrank objects
        "a way in",  # A3, C6: example nouns the model copied
        "handle to grip",
        "wheels to roll",
        "kg/m3",  # A5: weights per 1,000 cm3 instead
        "cabinets",  # no nouns in the construction advice either
    ],
)
def test_no_arms_text_brings_back_what_the_review_removed(gone: str) -> None:
    for arm in ARMS.values():
        assert gone not in PACK.instructions(arm)


def test_every_arm_defines_touch_once_and_says_how_parts_meet() -> None:
    for arm in ARMS.values():
        text = PACK.instructions(arm)
        assert "Meeting only along an edge or at\na corner is not touching" in text  # C1, A6
        assert "one ends at the other's face" in text  # C2
        assert "weighs at most 500 kg" in text


# --- the call texts -------------------------------------------------------------------------------------------------


def test_each_examples_list_and_r1p_object_pass_every_check_under_t2() -> None:
    for ex, (prompt, listed) in zip(PACK.examples, TEXTS.list_examples, strict=True):
        assert ex["prompt"] == prompt
        r1p = json.dumps({"format": "r1p", **{k: v for k, v in ex["r1_h3"].items() if k not in ("format", "parts")}})
        assert not breaks_schema(r1p, json.loads(r1p), TEXTS.schemas[texts.R1P], grammar=False)
        c = checked(insert(r1p, listed, grammar=True), B3)
        assert c.m1_pass, (prompt, c.fault)
        assert c.rule_faults == (), prompt
        assert listcheck.list_faults(listed, c) == (), prompt


def test_r1p_is_r1_h3_without_parts_and_round_1_is_a_list_then_that_object() -> None:
    r1p = TEXTS.schemas[texts.R1P]
    assert list(r1p["properties"]) == ["format", "intent", "name", "primitives"] == r1p["required"]
    assert r1p["properties"]["format"] == {"const": "r1p"}
    round_1 = TEXTS.schemas[texts.ROUND_1]
    assert list(round_1["properties"]) == texts.ROUND_KEY_ORDER == round_1["required"]
    ex = PACK.examples[0]["r1_h3"]
    _, listed = TEXTS.list_examples[0]
    parts = json.loads(texts.parts_reply(listed))["parts"]
    reply = {"format": "round-1", "parts": parts, **{k: ex[k] for k in ("intent", "name", "primitives")}}
    assert not breaks_schema(json.dumps(reply), reply, round_1, grammar=False)


def test_the_list_call_sends_its_rules_four_examples_and_the_prompt() -> None:
    messages = texts.list_messages(TEXTS, "a wooden bench")
    assert [m["role"] for m in messages] == ["system", *(["user", "assistant"] * 4), "user"]
    assert messages[-1]["content"] == "Design: a wooden bench"
    assert ", ".join(INST.functions) in messages[0]["content"]
    assert "$" not in messages[0]["content"]
    for m in messages[2:-1:2]:
        assert isinstance(check_list(m["content"], "stop"), PartsList)


def test_under_t2_the_geometry_call_builds_the_fixed_list_and_is_never_asked_for_parts() -> None:
    """A2, B-2: H1's reply (a `parts` key, format r1) and the scope sentence (build every named part) are replaced."""
    text = texts.geometry_instructions(PACK, TEXTS, B3, t2=True)
    assert '"format": "r1p"' in text
    assert '"parts": [...]' not in text
    assert "Build every part the request names" not in text
    assert "The list is fixed" in text
    assert "Build every part the request names" in texts.geometry_instructions(PACK, TEXTS, B3, t2=False)


def test_the_geometry_calls_messages_give_each_list_numbered() -> None:
    _, listed = TEXTS.list_examples[0]
    messages = texts.geometry_messages(PACK, TEXTS, B3, "a wooden bench", listed)
    assert [m["role"] for m in messages] == ["system", *(["user", "assistant"] * 4), "user"]
    assert messages[-1]["content"] == (
        "Design: a wooden bench\n\nParts list, fixed:\n"
        "0: seat (seat), 1 or more primitives, on legs\n1: legs (leg), 4 or more primitives, on floor"
    )
    assert json.loads(messages[2]["content"])["format"] == "r1p"


def test_a_round_carries_the_geometry_rules_one_goal_and_no_fault_paragraph() -> None:
    """S-12, S-6, A12: the same rules in the same words, one goal, nothing that promises how it is judged."""
    for t2 in (False, True):
        text = texts.round_instructions(PACK, TEXTS, B3, t2=t2)
        assert text.endswith(TEXTS.round_goal)
        assert "weighs at most 500 kg" in text
        assert "you are asked for a corrected object" not in text  # H2's fault paragraph: no fault is fed in a round
        assert "better" not in text
    assert '"format": "round-1"' in texts.round_instructions(PACK, TEXTS, B3, t2=True)
    assert '"format": "round-1"' not in texts.round_instructions(PACK, TEXTS, B3, t2=False)


# --- refusals -------------------------------------------------------------------------------------------------------


def _edited(tmp_path: Path, edit: Any) -> Path:
    raw = yaml.safe_load(texts.TEXTS_5.read_text())
    edit(raw)
    out = tmp_path / "texts_05.yaml"
    out.write_text(yaml.safe_dump(raw, sort_keys=False))
    return out


def _part(raw: dict[str, Any], example: int, part: int) -> dict[str, Any]:
    found: dict[str, Any] = raw["list_call"]["examples"][example]["parts"][part]
    return found


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda r: r.update(version=2), "version 2 is not 1"),
        (lambda r: r.update(pack=4), "written for pack 4"),
        (lambda r: r.pop("done_1"), "missing keys"),
        (lambda r: r.update(list_call=[]), "list_call is a mapping"),
        (lambda r: r["list_call"].update(system="Plan it."), r"\$functions"),
        (lambda r: r["list_call"].update(system=3), "system must be text"),
        (lambda r: r["list_call"].update(user_template="Design: {request}"), "list user_template"),
        (lambda r: r["list_call"]["examples"].pop(), "one list per pack example"),
        (lambda r: r["list_call"]["examples"].reverse(), "pack 5's prompts, in order"),
        (lambda r: r["list_call"]["examples"].__setitem__(0, "x"), "each example is a mapping"),
        (lambda r: _part(r, 0, 1).update(on=["seat"]), "fails the list check"),
        (lambda r: _part(r, 0, 1).update(function="post"), "isn't its example's plan"),
        (lambda r: _part(r, 0, 1).update(count=3), "counts aren't its example's built primitives"),
        (lambda r: r.update(geometry_t2="x"), "geometry_t2 is a mapping"),
        (lambda r: r["geometry_t2"]["slots"].update(nope="x"), r"\['nope'\] are no slots of pack 5"),
        (lambda r: r["geometry_t2"].update(slots=["scope"]), "maps slot names to their texts"),
        (lambda r: r["geometry_t2"].update(part_line="{index}: {name}"), "part_line must name"),
        (lambda r: r["geometry_t2"].update(user_template="Design: {prompt}"), "geometry user_template"),
        (lambda r: r.update(round=1), "round is a mapping"),
        (lambda r: r["round"]["headings"].pop("view"), "headings are text"),
        (lambda r: r["round"]["slots_t2"].update(scope=1), "maps slot names to their texts"),
        (lambda r: r["round"].update(goal=""), "goal must be text"),
        (lambda r: r["done_1"]["properties"].update(format={"const": "done-2"}), "done_1 must be"),
    ],
)
def test_the_texts_file_is_refused_unless_it_holds_to_pack_5(tmp_path: Path, edit: Any, match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        texts.read_texts(_edited(tmp_path, edit), PACK)


def test_the_shipped_texts_file_reads_and_its_hash_is_its_bytes() -> None:
    assert TEXTS.sha256 == hashlib.sha256(texts.TEXTS_5.read_bytes()).hexdigest()
    assert TEXTS.number == PACK.number
