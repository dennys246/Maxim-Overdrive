"""The parts list (brief §4, T2): its schema file, its reader and three refusals, its insertion into r1's plan, the
list check and their sentences. A trust boundary: every refusal path is tested."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import protocol
import pytest
import yaml
from _support1c import B2, STOOL_LIST, STOOL_PRIMS, box, checked, listed, parts_text, r1p
from specgen1b import loop
from specgen1b.faults import Fault
from specgen1b.pack import R1_KEY_ORDER
from specgen1b.reply import PLAN_FORM
from specgen1b.strict import FileRefused
from specgen1c import feedback, listcheck, parts
from specgen1c.feedback import Sentences, count_sentence, history_line, list_message, load_sentences, read_sentences
from specgen1c.parts import FORMATS, PartsList, check_list, insert, parts_schema, read_formats

from simcore.core.imagination import DEFAULT_BUDGET

SCHEMA = parts_schema()
STOOL = check_list(parts_text(*STOOL_LIST), "stop")


def _cause(found: object) -> tuple[str, str | None, dict[str, int]]:
    assert isinstance(found, Fault), found
    return found.code, found.cause, found.at


# --- the schema file ------------------------------------------------------------------------------------------------


def test_the_schema_copies_pack_5s_part_name_pattern_and_the_instruments_functions() -> None:
    item = SCHEMA["properties"]["parts"]["items"]["properties"]
    pack5 = yaml.safe_load(parts.PACK_5.read_text())["schemas"]["r1_h3"]["properties"]["parts"]["items"]["properties"]
    assert item["name"]["pattern"] == pack5["name"]["pattern"] == item["on"]["anyOf"][1]["items"]["pattern"]
    assert item["function"]["enum"] == pack5["function"]["enum"]
    assert parts.MAX_PRIMITIVES == DEFAULT_BUDGET.max_primitives == 32


def _edited_formats(tmp_path: Path, edit: Any) -> Path:
    raw = yaml.safe_load(FORMATS.read_text())
    edit(raw)
    out = tmp_path / "formats.yaml"
    out.write_text(yaml.safe_dump(raw))
    return out


def _item(raw: dict[str, Any]) -> dict[str, Any]:
    item: dict[str, Any] = raw["parts_1"]["properties"]["parts"]["items"]["properties"]
    return item


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda r: r.update(version=2), "version 2 is not 1"),
        (lambda r: r.update(extra=1), "unknown keys"),
        (lambda r: _item(r)["name"].update(pattern="^[a-z]+$"), r"pack_05\.yaml's"),
        (lambda r: _item(r)["on"]["anyOf"][1]["items"].update(pattern="^[a-z]+$"), r"pack_05\.yaml's"),
        (lambda r: _item(r)["function"]["enum"].append("lamp"), "function enum"),
        (lambda r: r["parts_1"]["properties"]["parts"].update(maxItems=17), r"the parts cap must be pack_05\.yaml's"),
        (lambda r: _item(r)["on"]["anyOf"][1].update(maxItems=5), r"an on list's cap must be pack_05\.yaml's"),
        (lambda r: r.update(parts_1=[]), "parts_1 isn't the schema this code reads"),
        (lambda r: _item(r).update(where=_item(r).pop("on")), "parts_1 isn't the schema this code reads"),
        (lambda r: _item(r)["on"].update(anyOf=[]), "parts_1 isn't the schema this code reads"),
    ],
)
def test_the_formats_file_is_refused_unless_its_copies_match_their_owners(
    tmp_path: Path, edit: Any, match: str
) -> None:
    with pytest.raises(FileRefused, match=match):
        read_formats(_edited_formats(tmp_path, edit))


def test_the_formats_file_is_refused_against_a_pack_with_another_pattern(tmp_path: Path) -> None:
    pack = yaml.safe_load(parts.PACK_5.read_text())
    pack["schemas"]["r1_h3"]["properties"]["parts"]["items"]["properties"]["name"]["pattern"] = "^[a-z]{1,4}$"
    other = tmp_path / "pack_05.yaml"
    other.write_text(yaml.safe_dump(pack))
    with pytest.raises(FileRefused, match=r"pack_05\.yaml's"):
        read_formats(FORMATS, other)


@pytest.mark.parametrize(
    "edit",
    [
        lambda p: p["schemas"].pop("r1_h3"),
        lambda p: p.update(schemas=["r1_h3"]),
        lambda p: p["schemas"].update(r1_h3=None),
        lambda p: p["schemas"].update(r1_h3={}),
        lambda p: p["schemas"]["r1_h3"]["properties"]["parts"].pop("maxItems"),
    ],
)
def test_the_formats_file_is_refused_by_name_against_a_pack_whose_r1_h3_is_another_shape(
    tmp_path: Path, edit: Any
) -> None:
    pack = yaml.safe_load(parts.PACK_5.read_text())
    edit(pack)
    other = tmp_path / "pack_05.yaml"
    other.write_text(yaml.safe_dump(pack))
    with pytest.raises(FileRefused, match=r"pack_05\.yaml: r1_h3 isn't the schema"):
        read_formats(FORMATS, other)


# --- parts_read -----------------------------------------------------------------------------------------------------


def test_a_good_list_reads_as_written() -> None:
    assert isinstance(STOOL, PartsList)
    assert STOOL.names() == ("seat", "legs")
    assert STOOL.parts[1] == parts.ListedPart("legs", "named", 2, "leg", ("floor",))


_RAW_COUNT = '{"format": "parts-1", "parts": [{"name": "a", "source": "named", "count": COUNT, "function": "top", '
_RAW_COUNT += '"on": ["floor"]}]}'
GOOD: dict[str, Any] = {"format": "parts-1", "parts": [listed("block", ["floor"])]}


def _with(**changes: Any) -> str:
    part = {**GOOD["parts"][0], **changes}
    return json.dumps({"format": "parts-1", "parts": [part]})


@pytest.mark.parametrize(
    "content",
    [
        "",
        "not json",
        '{"format": "parts-1", "format": "parts-1", "parts": []}',  # a repeated key
        _RAW_COUNT.replace("COUNT", "NaN"),
        _RAW_COUNT.replace("COUNT", "9007199254740993"),
        _RAW_COUNT.replace("COUNT", "1e999"),
        "[" * 100_000 + "]" * 100_000,  # too deep to parse
        "[]",  # not an object
        json.dumps({"format": "parts-2", "parts": GOOD["parts"]}),
        json.dumps({"format": "parts-1", "parts": []}),
        json.dumps({"format": "parts-1", "parts": GOOD["parts"] * 17}),
        json.dumps({**GOOD, "note": "x"}),
        _with(count=0),
        _with(count=9),
        _with(count=2.0),
        _with(count=True),
        _with(source="guessed"),
        _with(function="lamp"),
        _with(name="Block"),
        _with(name="a_very_long_name"),
        _with(name="block\n"),  # JSON Schema's pattern searches, and "$" matches before a final newline
        json.dumps({"format": "parts-1", "parts": [listed("block", ["floor"]), listed("top", ["block\n"])]}),
        _with(on=[]),
        _with(on=["a", "b", "c", "d", "e"]),
        _with(on="floor"),
        json.dumps({"format": "parts-1", "parts": [{k: v for k, v in GOOD["parts"][0].items() if k != "source"}]}),
    ],
)
def test_a_reply_that_isnt_one_parts_list_of_the_form_is_parts_read(content: str) -> None:
    assert _cause(check_list(content, "stop")) == ("parts_read", "form", {})


def test_a_truncated_reply_is_parts_read_before_it_is_parsed() -> None:
    assert _cause(check_list(parts_text(*STOOL_LIST), "length")) == ("parts_read", "truncated", {})


# --- parts_ref ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("given", "cause", "at"),
    [
        ([listed("a", ["floor"]), listed("b", ["a"]), listed("a", ["b"])], "duplicate_name", {"part": 2, "other": 0}),
        ([listed("a", ["floor"]), listed("floor", ["a"])], "floor_name", {"part": 1}),
        ([listed("a", ["floor"]), listed("b", ["c"])], "on_unknown", {"part": 1, "entry": 0}),
        ([listed("a", ["floor"]), listed("b", ["a", "floor"])], "on_floor_mixed", {"part": 1, "entry": 1}),
        ([listed("a", ["floor"]), listed("b", ["a", "b"])], "on_self", {"part": 1}),
        ([listed("a", ["floor"]), listed("b", ["c"]), listed("c", ["b"])], "no_chain", {"part": 1}),
        # the causes' order: a duplicate is found before a part named floor, a floor name before floor beside names,
        # floor beside names before an unknown entry
        ([listed("floor", ["x"]), listed("floor", ["floor"])], "duplicate_name", {"part": 1, "other": 0}),
        ([listed("floor", ["x"])], "floor_name", {"part": 0}),
        ([listed("a", ["x", "floor"])], "on_floor_mixed", {"part": 0, "entry": 1}),
        ([listed("a", ["x", "a"])], "on_unknown", {"part": 0, "entry": 0}),
        ([listed("a", ["a"]), listed("b", ["c"])], "on_unknown", {"part": 1, "entry": 0}),
        ([listed("a", ["a"])], "on_self", {"part": 0}),
    ],
)
def test_each_parts_ref_cause_in_the_briefs_order(given: list[dict[str, Any]], cause: str, at: dict[str, int]) -> None:
    assert _cause(check_list(parts_text(*given), "stop")) == ("parts_ref", cause, at)


def test_a_chain_through_other_parts_reaches_the_floor_in_any_order() -> None:
    chain = [listed("top", ["mid"]), listed("mid", ["low", "top"]), listed("low", ["floor"])]
    assert isinstance(check_list(parts_text(*chain), "stop"), PartsList)


# --- parts_budget ---------------------------------------------------------------------------------------------------


def _many(n: int, count: int = 1) -> str:
    return parts_text(listed("p0", ["floor"], count), *(listed(f"p{i}", ["p0"], count) for i in range(1, n)))


def test_twelve_parts_pass_and_thirteen_are_parts_budget() -> None:
    assert isinstance(check_list(_many(12), "stop"), PartsList)
    assert _cause(check_list(_many(13), "stop")) == ("parts_budget", "parts", {"count": 13, "limit": 12})


def test_counts_summing_past_the_engines_primitive_limit_are_parts_budget() -> None:
    assert isinstance(check_list(_many(4, 8), "stop"), PartsList)  # 32: at the limit
    five = parts_text(
        listed("p0", ["floor"], 8), *(listed(f"p{i}", ["p0"], 6) for i in range(1, 5)), listed("p5", ["p0"], 1)
    )
    assert _cause(check_list(five, "stop")) == ("parts_budget", "primitives", {"count": 33, "limit": 32})
    assert isinstance(STOOL, PartsList)  # the stool lists 3 primitives: the limit is the one passed, not a copy
    assert parts.parts_budget(STOOL.parts, max_primitives=3) is None
    assert _cause(parts.parts_budget(STOOL.parts, max_primitives=2)) == (
        "parts_budget",
        "primitives",
        {"count": 3, "limit": 2},
    )


def test_references_are_checked_before_the_budget() -> None:
    thirteen = [listed("p0", ["floor"]), *(listed(f"p{i}", ["p0"]) for i in range(1, 12)), listed("p0", ["floor"])]
    assert _cause(check_list(parts_text(*thirteen), "stop"))[:2] == ("parts_ref", "duplicate_name")


# --- insertion into r1's plan ---------------------------------------------------------------------------------------


def test_the_list_becomes_r1s_plan_with_each_on_resolved_to_indices() -> None:
    assert isinstance(STOOL, PartsList)
    text = insert(r1p(*STOOL_PRIMS), STOOL, grammar=True)
    r1 = json.loads(text)
    assert list(r1) == R1_KEY_ORDER
    assert r1["format"] == "r1"
    assert r1["parts"] == [
        {"name": "seat", "function": "seat", "rests_on": [1]},
        {"name": "legs", "function": "leg", "rests_on": ["floor"]},
    ]
    c = checked(text)
    assert c.m1_pass
    assert loop.passes(B2, c)
    assert c.converted is not None
    assert c.converted.owners == (0, 1, 1)


def test_a_reply_outside_r1ps_form_never_brings_its_own_plan() -> None:
    assert isinstance(STOOL, PartsList)
    own = json.dumps({"format": "r1", "intent": "x", "name": "thing", "parts": [], "primitives": STOOL_PRIMS})
    for text in (own, r1p(*STOOL_PRIMS).replace('"r1p"', '"r1"')):
        inserted = insert(text, STOOL, grammar=True)
        assert "parts" not in json.loads(inserted)
        c = checked(inserted)
        assert c.fault is not None
        assert c.fault.code == PLAN_FORM


@pytest.mark.parametrize("content", ["no json here", '{"a": ' + "1" * 5000 + "}"])
def test_a_reply_that_doesnt_parse_is_passed_on_for_step_1_to_refuse(content: str) -> None:
    assert isinstance(STOOL, PartsList)
    assert insert(content, STOOL, grammar=True) == content
    assert checked(content).klass == protocol.PARSE_FAILURE


# --- the list check -------------------------------------------------------------------------------------------------


def test_a_part_with_fewer_primitives_than_listed_is_parts_count_every_one_in_order() -> None:
    assert isinstance(STOOL, PartsList)
    three = check_list(parts_text(listed("seat", ["legs"], 2), listed("legs", ["floor"], 4)), "stop")
    assert isinstance(three, PartsList)
    c = checked(insert(r1p(*STOOL_PRIMS), three, grammar=True))
    assert c.step5_ran
    found = listcheck.list_faults(three, c)
    assert [f.at for f in found] == [{"part": 0, "count": 2, "built": 1}, {"part": 1, "count": 4, "built": 2}]
    assert {f.code for f in found} == {"parts_count"}
    assert not listcheck.passes(B2, c, found)
    assert listcheck.passes(B2, c, listcheck.list_faults(STOOL, c))


def test_the_list_check_runs_only_after_step_5() -> None:
    assert isinstance(STOOL, PartsList)
    floating = r1p(box([0, 0, 30], [40, 40, 34], 0), box([0, 0, 0], [4, 40, 20], 1))  # the seat rests on nothing
    c = checked(insert(floating, STOOL, grammar=True))
    assert not c.step5_ran
    assert listcheck.list_faults(STOOL, c) == ()


# --- the sentences --------------------------------------------------------------------------------------------------


def test_every_list_cause_has_its_indices_and_its_sentences_slots() -> None:
    assert set(feedback.LIST_AT) == set(feedback.LIST_SLOTS)
    gives = {"part": {"name"}, "entry": {"entry"}, "count": {"count"}, "limit": {"limit"}, "other": set()}
    for key, at in feedback.LIST_AT.items():  # each sentence's slots come from what its fault carries
        assert feedback.LIST_SLOTS[key] <= set().union(*(gives[k] for k in at)), key
    causes = {c.__name__.lstrip("_") for c in parts.PARTS_REF_CAUSES}
    assert {cause for code, cause in feedback.LIST_AT if code == "parts_ref"} == causes


WRITTEN = PartsList(
    (
        parts.ListedPart("seat", "named", 1, "seat", ("legs",)),
        parts.ListedPart("legs", "named", 2, "leg", ("seat", "floor")),
    )
)


def test_every_list_fault_has_its_sentence_and_the_closing() -> None:
    s = load_sentences()
    for (code, cause), at in feedback.LIST_AT.items():
        f = Fault(parts.LIST_STEP, code, cause, tuple((k, 1) for k in sorted(at)))
        text = list_message(f, WRITTEN, s)
        assert text.startswith(f"{code}: ")
        assert text.endswith(s.closing_list)
        assert "{" not in text
        assert "part 1" not in text  # the list call's faults name parts as the model did, never by index


@pytest.mark.parametrize(
    ("given", "said"),
    [
        (
            [listed("a", ["floor"]), listed("b", ["c"])],
            "parts_ref: b's on list names c, which is not a part in the list.",
        ),
        (
            [listed("a", ["floor"]), listed("b", ["a", "floor"])],
            "parts_ref: b's on list names floor with other entries",
        ),
        ([listed("a", ["floor", "floor"])], "parts_ref: a's on list names floor with other entries"),  # delta 1, N-a
        ([listed("a", ["floor"]), listed("a", ["floor"])], "parts_ref: two parts are named a;"),
        ([listed("a", ["a"])], "parts_ref: a's on list names a itself."),
    ],
)
def test_a_refused_lists_message_names_its_parts_as_written(given: list[dict[str, Any]], said: str) -> None:
    text = parts_text(*given)
    f = check_list(text, "stop")
    assert isinstance(f, Fault)
    written = parts.read_parts(text, "stop", parts.parts_schema())
    assert isinstance(written, PartsList)
    assert list_message(f, written).startswith(said)


def test_a_budget_message_gives_the_count_found_and_the_limit() -> None:
    f = check_list(_many(13), "stop")
    assert isinstance(f, Fault)
    assert list_message(f).startswith("parts_budget: the list has 13 parts; the most it may have is 12.")


def test_a_count_sentence_names_the_part_by_its_listed_name() -> None:
    assert isinstance(STOOL, PartsList)
    f = Fault(listcheck.COUNT_STEP, "parts_count", None, (("part", 1), ("count", 2), ("built", 1)))
    assert count_sentence(f, STOOL) == "parts_count: part 1 (legs) needs at least 2 primitives and has 1."
    with pytest.raises(KeyError, match="parts_count"):
        count_sentence(Fault(listcheck.COUNT_STEP, "parts_count", None, (("part", 1),)), STOOL)


def test_a_fault_whose_indices_dont_fit_its_cause_is_a_bug() -> None:
    with pytest.raises(KeyError, match="parts_ref"):
        list_message(Fault(parts.LIST_STEP, "parts_ref", "on_self", (("primitive", 1),)), WRITTEN)
    with pytest.raises(KeyError, match="parts_ref"):  # an index the cause doesn't carry is never dropped silently
        list_message(Fault(parts.LIST_STEP, "parts_ref", "on_self", (("part", 1), ("entry", 0))), WRITTEN)
    with pytest.raises(KeyError, match="no written list"):  # a part's name needs the list the model wrote
        list_message(Fault(parts.LIST_STEP, "parts_ref", "on_self", (("part", 1),)))


def test_history_lines_name_their_round_and_no_code_or_metric() -> None:
    assert history_line(1, "kept") == "round 1's revision replaced the object."
    assert history_line(2, "failed_m1").startswith("round 2's revision was not used: ")
    for outcome in feedback.ROUND_OUTCOMES:
        line = history_line(3, outcome)
        assert "_" not in line
        assert "M1" not in line
        assert "better" not in line  # the replacement rule never judges "better" (the prompt review's A12)


def test_each_not_used_line_says_only_what_its_outcome_established() -> None:
    """Delta 1, N3 and D6: a revision is not kept for a new flag or more of any one kind of fault (rounds.replaces),
    so "more faults" overclaimed a trade; M1 covers every rule the round's text states, not the format alone."""
    said = "round 1's revision was not used: "
    assert history_line(1, "not_kept") == said + "something in it was worse than in the object it would have replaced."
    assert history_line(1, "failed_m1") == said + "it broke one of the rules in the instructions."
    assert history_line(1, "list_refused") == said + "its parts list was refused."


def _edited_feedback(tmp_path: Path, edit: Any) -> Path:
    raw = yaml.safe_load(feedback.FEEDBACK.read_text())
    edit(raw)
    out = tmp_path / "feedback.yaml"
    out.write_text(yaml.safe_dump(raw))
    return out


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda r: r.update(version=0), "version 0 is not 1"),
        (lambda r: r.pop("rounds"), "missing keys"),
        (lambda r: r["list_faults"]["parts_ref"].pop("on_self"), "expected"),
        (lambda r: r["list_faults"]["parts_ref"].update(on_self="part {part} is on itself."), "on_self"),
        (lambda r: r.update(closing_list="Reply {now}."), "closing_list"),
        (lambda r: r.update(parts_count="part {part} is short."), "parts_count"),
        (lambda r: r["rounds"].update(kept="kept."), "kept"),
        (lambda r: r["rounds"].update(other="round {round}."), "expected"),
        (lambda r: r["list_faults"]["parts_read"].update(form=3), "form"),
        (lambda r: r["list_faults"].update(parts_read="x"), "list_faults maps each code"),
        (lambda r: r.update(list_faults=[]), "list_faults maps each code"),
        (lambda r: r.update(rounds=["kept"]), "rounds maps each outcome"),
        (lambda r: r.update(closing_list="Reply {now."), "isn't a format string"),
        (lambda r: r["rounds"].update(kept="round {round!z} was kept."), "isn't a format string"),
        (lambda r: r["rounds"].update(kept="round {round:{x}} was kept."), "isn't a format string"),
        (lambda r: r["rounds"].update(kept="round {round:Q} was kept."), "isn't a format string"),
    ],
)
def test_the_sentence_file_is_refused_unless_every_sentence_names_its_slots(
    tmp_path: Path, edit: Any, match: str
) -> None:
    with pytest.raises(FileRefused, match=match):
        read_sentences(_edited_feedback(tmp_path, edit))


def test_the_shipped_sentence_file_reads() -> None:
    assert isinstance(read_sentences(feedback.FEEDBACK), Sentences)
