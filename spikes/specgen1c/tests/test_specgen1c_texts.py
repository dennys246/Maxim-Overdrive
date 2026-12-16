"""Pack 5 and stage 1c's call texts (O165): pack 5 read by stage 1b's own reader, ``texts_05.yaml`` held to it, the
messages each call sends, and the prompt review's text findings pinned so a later edit can't bring them back."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from _support1c import INST, PACK_4, checked
from specgen1b.arms import ARMS
from specgen1b.pack import read_pack
from specgen1b.reply import breaks_schema
from specgen1b.strict import FileRefused
from specgen1c import listcheck, parts, texts
from specgen1c.parts import PartsList, check_list, insert

B3 = ARMS["B3"]
PACK = read_pack(parts.PACK_5, INST)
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
        "sits beside its frame",  # delta 1, D3: a pane fills its frame's opening
        "never as a solid block",  # D4: panels only as a remedy for weight
        "then up to two more",  # D9: the name rule in words that say what the words are
        "request needs",  # D2: every call's scope is the request's named parts
        "overlapping another",  # D5: overlaps within a part count too
        "build each part on it",  # D8: "on" is the part-to-part relation
    ],
)
def test_no_text_any_call_sends_brings_back_what_the_review_removed(gone: str) -> None:
    for text in _every_text():
        assert gone not in _flat(text)


def _flat(text: str) -> str:
    return " ".join(text.split())


def _every_text() -> list[str]:
    """Every system text and goal a call sends: each arm's, the list call's, and under each of T2 or not, B3's
    geometry call's and round's."""
    found = [PACK.instructions(arm) for arm in ARMS.values()] + [TEXTS.list_system]
    for t2 in (False, True):
        found += [texts.geometry_instructions(PACK, TEXTS, B3, t2=t2), texts.round_instructions(PACK, TEXTS, B3, t2=t2)]
    return found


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


def test_a_round_keeps_the_geometry_calls_words_but_its_fault_paragraph_and_under_t2_its_reply_and_scope() -> None:
    """Delta 1, D2 and N2: the round replaces only what brief §5 names."""
    goal = "\n\n" + TEXTS.round_goal
    no_checks = texts.instructions(PACK, B3, {"checks": ""}).rstrip()
    assert texts.round_instructions(PACK, TEXTS, B3, t2=False) == no_checks + goal
    t2_slots = {**TEXTS.t2_slots, "checks": "", **{k: TEXTS.round_slots_t2[k] for k in ("scope", "reply")}}
    assert texts.round_instructions(PACK, TEXTS, B3, t2=True) == texts.instructions(PACK, B3, t2_slots).rstrip() + goal
    assert _flat(TEXTS.round_slots_t2["scope"]).startswith(_flat(PACK.slots["scope"]) + " ")


NAME_RULE = (
    "one to three words of lowercase letters or digits joined by _, the first at most 8 characters and each other at "
    "most 7"
)


def test_a_t2_round_states_the_lists_item_form_and_caps_as_the_list_call_does() -> None:
    """Delta 1, D1 and N1: the round may revise the list, which is held to the list call's refusals first."""
    list_call, t2_round = _flat(TEXTS.list_system), _flat(texts.round_instructions(PACK, TEXTS, B3, t2=True))
    caps = [f"at most {parts.MAX_PARTS} parts", f"add up to at most {parts.MAX_PRIMITIVES}", "no part is named floor"]
    for said in (NAME_RULE, ", ".join(INST.functions), *caps):
        assert said in list_call, said
        assert said in t2_round, said
    assert all(f'"{key}"' in t2_round for key in ("source", "count", "function", "on"))


def test_the_round_1_reply_text_names_its_keys_in_the_schemas_order() -> None:
    """Delta 1, N10: the prose and texts.ROUND_KEY_ORDER can't split."""
    first = TEXTS.round_slots_t2["reply"].split("\n- ")[0]
    at = [first.index(f'"{key}"') for key in texts.ROUND_KEY_ORDER]
    assert at == sorted(at)


def test_h1_states_the_name_rule_and_the_part_number_range() -> None:
    """Delta 1, D9 and N7: the part-name pattern in words, and the range step 3's plan_ref checks."""
    h1 = _flat(PACK.instructions(B3))
    assert NAME_RULE in h1
    assert "from 0 up to one less than the number of parts" in h1


def test_under_t2_the_geometry_call_names_the_three_faults_its_loop_feeds() -> None:
    """Delta 1, D7: T2's loop adds parts_count to H2's two faults."""
    assert "checked for three faults" in _flat(texts.geometry_instructions(PACK, TEXTS, B3, t2=True))
    assert "checked for two faults" in _flat(texts.geometry_instructions(PACK, TEXTS, B3, t2=False))


def test_the_round_goal_names_overlaps_within_a_part_and_the_requests_named_parts() -> None:
    assert "two primitives overlap" in _flat(TEXTS.round_goal)
    assert "a part the request names is missing" in _flat(TEXTS.round_goal)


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
        # O183: the round's list line names source as well
        (lambda r: r["round"].update(part_line=r["geometry_t2"]["part_line"]), "round part_line must name"),
        (lambda r: r["round"].pop("part_line"), "round: missing keys"),
        (lambda r: r["done_1"]["properties"].update(format={"const": "done-2"}), "done_1 must be"),
        # delta 1, S-b: each was a traceback, or accepted and a crash when the text was used
        (lambda r: r["list_call"].update(user_template="Design: {prompt"), "not a template of plain"),
        (lambda r: r["list_call"].update(user_template="Design: {prompt!r}"), "not a template of plain"),
        (lambda r: r["list_call"].update(system=r["list_call"]["system"] + " $"), r"\$ placeholders"),
        (lambda r: r["list_call"].update(system=r["list_call"]["system"] + " $other"), r"\$ placeholders"),
        (lambda r: r["geometry_t2"].update(part_line=r["geometry_t2"]["part_line"] + "{count:{index}}"), "plain"),
        (lambda r: r["geometry_t2"]["slots"].update(scope="Build it from $nothing."), r"scope: its \$ placeholders"),
    ],
)
def test_the_texts_file_is_refused_unless_it_holds_to_pack_5(tmp_path: Path, edit: Any, match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        texts.read_texts(_edited(tmp_path, edit), PACK)


def test_the_shipped_texts_file_reads_and_its_hash_is_its_bytes() -> None:
    assert TEXTS.sha256 == hashlib.sha256(texts.TEXTS_5.read_bytes()).hexdigest()
    assert TEXTS.number == PACK.number


def test_a_t2_round_may_remove_only_an_unnamed_part_and_both_texts_define_count_alike() -> None:
    """Delta 2, E2: removal is bounded as adding is. Delta 3, F5: "count" is the number planned, not "the fewest",
    which would cue a low count and weaken parts_count; the round's next bullet says built parts have at least it."""
    assert "remove a part the request doesn't name and the object can do its job without" in _flat(
        TEXTS.round_slots_t2["scope"]
    )
    for text in (TEXTS.list_system, TEXTS.round_slots_t2["reply"]):
        assert "how many primitives" in _flat(text)
        assert "fewest" not in _flat(text)
    assert "Each part has at least its count of primitives" in _flat(TEXTS.round_slots_t2["reply"])


def test_a_list_holding_a_yaml_date_is_refused_not_a_traceback(tmp_path: Path) -> None:
    """Delta 1, S-b: the strict YAML reader builds a date from an unquoted 2020-01-01, which JSON has no form for.
    The date is written as YAML text, so the test imports no clock module."""
    out = _edited(tmp_path, lambda r: _part(r, 0, 1).update(on=["DATE_HERE"]))
    out.write_text(out.read_text().replace("DATE_HERE", "2020-01-01"))
    with pytest.raises(FileRefused, match="isn't JSON"):
        texts.read_texts(out, PACK)
