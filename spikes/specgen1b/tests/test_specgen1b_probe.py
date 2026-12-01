"""The grammar probe's checker (checklist W14): it must see every way a reply can break r1's schema or key order."""

from __future__ import annotations

import json
from pathlib import Path

import generate
import pytest
from _support import ARMS_YAML, CLEAN, INST, PACK_PATH, FakeModel, pack
from specgen1b import probe_grammar, recount_d6
from specgen1b.arms import ARMS

R1 = pack().schema(ARMS["B1"])
H3 = pack().schema(ARMS["B3"])


def test_every_example_reply_holds_its_schema_and_key_order() -> None:
    for ex in pack().examples:
        assert probe_grammar.check_reply(generate.compact(ex["r1"]), R1) == []
        assert probe_grammar.check_reply(generate.compact(ex["r1_h3"]), H3) == []
        assert probe_grammar.check_reply(generate.compact(ex["r0"]), pack().schemas["r0"]) == []


def _edit(edit: object) -> str:
    d = json.loads(CLEAN)
    edit(d)  # type: ignore[operator]
    return json.dumps(d)


@pytest.mark.parametrize(
    ("reply", "where"),
    [
        (json.dumps({k: json.loads(CLEAN)[k] for k in ("intent", "format", "name", "parts", "primitives")}), "order"),
        (json.dumps({k: json.loads(CLEAN)[k] for k in ("format", "intent", "name", "primitives", "parts")}), "order"),
        (_edit(lambda d: d["primitives"][0].update(part=16)), "over 15"),
        (_edit(lambda d: d["primitives"][0].update(part=-1)), "under 0"),
        (_edit(lambda d: d["parts"][0].update(rests_on=[16])), "no alternative"),
        (_edit(lambda d: d["parts"][0].update(rests_on=[])), "0 items"),
        (_edit(lambda d: d["parts"][0].update(rests_on=["floor"] * 5)), "5 items"),
        (_edit(lambda d: d["parts"][0].update(name="a_very_long_part_name_indeed")), "doesn't match"),
        (_edit(lambda d: d["parts"][0].update(function="lamp")), "enum"),
        (_edit(lambda d: d["primitives"][0].update(max_cm=[20, 20, 301])), "no alternative"),
        (_edit(lambda d: d.update(format="r0")), "isn't 'r1'"),
        (_edit(lambda d: d.pop("parts")), "missing parts"),
        (_edit(lambda d: d.update(extra=1)), "unknown key extra"),
        (_edit(lambda d: d["primitives"][0].update(part=True)), "no alternative"),
        ('{"format": "r1"', "not JSON"),
    ],
)
def test_the_checker_finds_each_break(reply: str, where: str) -> None:
    found = probe_grammar.check_reply(reply, R1)
    assert any(where in f for f in found), found


def test_a_primitives_part_must_come_first() -> None:
    d = json.loads(CLEAN)
    d["primitives"][0] = {k: d["primitives"][0][k] for k in ("kind", "part", "min_cm", "max_cm", "material")}
    assert probe_grammar.check_reply(json.dumps(d), R1) == ["$.primitives[0]: matches no alternative "
        "($.primitives[0]: keys in the order ['kind', 'part', 'min_cm', 'max_cm', 'material'], not the schema's "
        "['part', 'kind', 'min_cm', 'max_cm', 'material'])"]  # fmt: skip
    h3 = json.loads(generate.compact(pack().examples[0]["r1_h3"]))
    h3["primitives"][0]["size_cm"] = [0, 10, 10]
    assert probe_grammar.check_reply(json.dumps(h3), H3)


def test_the_probe_reports_each_reply_that_breaks_the_grammar() -> None:
    bad = _edit(lambda d: d["primitives"][0].update(part=16))
    clean_h3 = generate.compact(pack().examples[0]["r1_h3"])
    model = FakeModel([CLEAN, bad, generate.Reply("", "length", 0, 1, 1), clean_h3, CLEAN, clean_h3])
    report = probe_grammar.probe(model, PACK_PATH, 1, [0, 1, 2])
    assert report["replies"] == 6
    assert [(v["arm"], v["seed"]) for v in report["violations"]] == [("B1", 1), ("B3", 1)]  # B3: r0's boxes break H3
    assert [b["response_format"]["json_schema"]["schema"] for b in model.bodies] == [R1] * 3 + [H3] * 3


def test_the_d6_recount_counts_faults_and_what_the_tolerance_decides(tmp_path: Path) -> None:
    rows = [
        {"kind": "header"},
        _sample(
            [
                {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 40], "material": "wood"},
                {"kind": "box", "min_cm": [20, 0, 0], "max_cm": [60, 40, 40], "material": "wood"},
            ]
        ),
        _sample(
            [
                {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 40], "material": "wood"},
                {"kind": "cylinder", "center_xy_cm": [60, 20], "radius_cm": 20, "z_cm": [0, 40], "material": "wood"},
            ]
        ),
        _sample([{"kind": "box", "min_cm": [0, 0, 0], "max_cm": [100, 100, 100], "material": "concrete"}]),
    ]
    path = tmp_path / "R-A3-dev.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    got = recount_d6.recount(path, INST.contact_tolerance_um, ARMS_YAML)
    assert got["counts"] == {"m1_pass": 2, "overlap": 1, "disconnected": 0, "either": 1, "has_cylinder": 1, "pairs": 2,
                             "verdict_decided_by_tolerance": 0}  # fmt: skip
    assert got["tolerance_decides"] == {"apart->touch": 1}  # the tangent cylinder: a line, contact only at 1 mm


def _sample(prims: list[dict]) -> dict:
    raw = json.dumps({"intent": "x", "name": "thing", "primitives": prims})
    return {"kind": "sample", "arm": "A3", "attempts": [{"raw": raw, "finish": "stop", "context_overflow": False}]}


@pytest.mark.parametrize(
    "reply",
    [
        '{"format": "r1", "intent": "x", "name": "a", "parts": [], "primitives": [{"part": ' + "9" * 5000 + "}]}",
        "[" * 200_000,
    ],
)
def test_the_checker_reports_the_breaks_it_hunts_instead_of_crashing(reply: str) -> None:
    found = probe_grammar.check_reply(reply, R1)  # TB5: a broken range or a runaway nesting is a violation
    assert found
    assert found[0].startswith(("not JSON", "nested"))


def test_the_probe_counts_the_truncated_replies_it_cannot_check() -> None:
    model = FakeModel([generate.Reply("", "length", 0, 1, 1), generate.Reply("", None, 0, 1, 1, context_overflow=True)]
                      + [CLEAN, generate.compact(pack().examples[0]["r1_h3"])] * 2)  # fmt: skip
    report = probe_grammar.probe(model, PACK_PATH, 1, [0, 1, 2])
    assert (report["replies"], report["truncated"], report["checked"]) == (6, 2, 4)
    assert (report["arms"], report["seeds"], len(report["prompts"])) == (["B1", "B3"], [0, 1, 2], 1)
