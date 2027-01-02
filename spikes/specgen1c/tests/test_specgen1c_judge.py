"""Step P's blind judging page (owner, 2026-12-29): the panel's two arms as sides A and B, which side each is changing
from row to row and named nowhere on the page, and the saved judgements decoded only against the blinding that made
them. The page's script runs in Chrome in test_specgen1c_pages_chrome.py."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
import test_specgen1c_panel as panel_tests
from _runs1c import STAGE1B_PROVENANCE, tree
from specgen1b import provenance as provenance_1b
from specgen1b.strict import FileRefused
from specgen1c import closed, judgepage, panelpage, runsets

BOTH = panel_tests.BOTH
runs, rs = panel_tests.runs, panel_tests.rs  # the panel's run fixtures, by name
_const = panel_tests._const  # noqa: SLF001 - the panel tests' reader of a page's constant


@pytest.fixture(autouse=True)
def _fixed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    monkeypatch.setattr(runsets, "current_tree", tree)


@pytest.fixture
def built(rs: runsets.RunSet) -> tuple[str, judgepage.Blinding]:
    return judgepage.build(rs, BOTH)


def test_each_row_holds_both_arms_and_which_is_a_changes_from_row_to_row(
    built: tuple[str, judgepage.Blinding], rs: runsets.RunSet
) -> None:
    _, b = built
    assert len(b.sides) == len(b.labels) == len(panelpage.panel_rows())
    assert {frozenset(pair) for pair in b.sides} == {frozenset(("p5-b3", "aa-t1"))}
    assert set(Counter(a for a, _ in b.sides)) == {"p5-b3", "aa-t1"}  # both arms are A somewhere
    assert judgepage.build(rs, BOTH)[1] == b  # one blinding for one set of runs


def test_the_page_names_no_arm_and_runs_its_items_in_side_order(
    built: tuple[str, judgepage.Blinding], rs: runsets.RunSet
) -> None:
    page, b = built
    for secret in ("p5-b3", "aa-t1", *rs.digests.values()):
        assert secret not in page
    items, rows = _const(page, "ITEMS"), _const(page, "ROWS")
    seen = []
    for r, row in enumerate(rows):
        assert [(c["step"], c["name"]) for c in row["cols"]] == [("side", "A"), ("side", "B")]
        for c in row["cols"]:
            if c["item"] >= 0:
                seen.append(c["item"])
                assert items[c["item"]]["id"] == f"{b.labels[r]}, side {c['name']}"
                assert items[c["item"]]["row"] == r
    assert seen == list(range(len(items)))  # no position gives an arm away
    assert f'const SIDES_DIGEST = "{b.digest}"' in page
    assert "<title>Stage 1c blind judging, step P</title>" in page


def test_a_panel_of_other_than_two_arms_is_refused(rs: runsets.RunSet) -> None:
    rows = panelpage.panel_rows()
    for cols in ([("P", "p5-b3")], [("P", "p5-b3"), ("T1", "aa-t1"), ("T1", "zz")]):
        with pytest.raises(FileRefused, match="compares two arms"):
            judgepage.blind_order(rs, cols, rows, [])


def test_a_row_side_with_no_object_stays_empty() -> None:
    b = judgepage.Blinding((("x", "y"),), ("f1 at seed 0",), "sha256:0", ((False, True),))
    row = {
        "label": "f1 at seed 0",
        "prompt": "p",
        "cols": [{"step": "P", "name": "x", "item": -1}, {"step": "P", "name": "y", "item": 0}],
    }
    items, rows = judgepage.blind([{"id": "old", "row": 0}], [row], b)
    assert [c["item"] for c in rows[0]["cols"]] == [-1, 0]
    assert items == [{"id": "f1 at seed 0, side B", "row": 0}]


def _file(tmp_path: Path, b: judgepage.Blinding, lines: list[Any], head: Any = None) -> Path:
    path = tmp_path / "judgements.jsonl"
    first = {"format": judgepage.FORMAT, "version": judgepage.VERSION, "sides": b.digest} if head is None else head
    path.write_text("\n".join(json.dumps(x) if not isinstance(x, str) else x for x in [first, *lines]) + "\n")
    return path


def test_saved_judgements_decode_to_the_arms_they_name(built: tuple[str, judgepage.Blinding], tmp_path: Path) -> None:
    _, b = built
    rows = [
        {"row": b.labels[0], "verdict": "A", "note": "door floats"},
        {"row": b.labels[1], "verdict": "B"},
        {"row": b.labels[2], "verdict": "same"},
        {"row": b.labels[3], "verdict": "bad"},
    ]
    got = judgepage.read_verdicts(_file(tmp_path, b, rows), b)
    lines, tally = judgepage.decode(got, b)
    assert lines[0] == f"{b.labels[0]}: {b.sides[0][0]} better (A was {b.sides[0][0]}): door floats"
    assert lines[1] == f"{b.labels[1]}: {b.sides[1][1]} better (A was {b.sides[1][0]})"
    assert tally[f"{b.sides[0][0]} better"] + tally[f"{b.sides[0][1]} better"] == 2
    assert (tally["same"], tally["both bad"], tally["unjudged"]) == (1, 1, len(b.labels) - 4)


@pytest.mark.parametrize(
    ("lines", "head", "match"),
    [
        ([], {"format": judgepage.FORMAT, "version": 1, "sides": "sha256:other"}, "isn't the judgements of this"),
        ([], {"format": judgepage.FORMAT, "version": 2, "sides": None}, "isn't the judgements of this"),
        ([], {"format": judgepage.FORMAT, "version": True, "sides": None}, "isn't the judgements of this"),
        (["{not json"], None, "line 2: not strict JSON"),
        (['{"row": "f1", "row": "f1", "verdict": "A"}'], None, "line 2: not strict JSON .a key appears twice"),
        ([{"row": "LABEL0", "verdict": "A", "extra": 1}], None, "line 2: missing keys .., unknown keys .'extra'."),
        ([{"row": "LABEL0"}], None, "line 2: missing keys .'verdict'."),
        ([["LABEL0", "A"]], None, "line 2: not a JSON object"),
        ([{"row": "nowhere", "verdict": "A"}], None, "not a row of this panel, or a row twice"),
        ([{"row": "LABEL0", "verdict": "A"}, {"row": "LABEL0", "verdict": "B"}], None, "a row twice"),
        ([{"row": "LABEL0", "verdict": "better"}], None, "a verdict is one of"),
        ([{"row": "LABEL0", "verdict": "A", "note": 3}], None, "a note is text"),
    ],
)
def test_a_file_that_isnt_this_blindings_whole_is_refused(
    built: tuple[str, judgepage.Blinding], tmp_path: Path, lines: list[Any], head: Any, match: str
) -> None:
    _, b = built
    real = [json.loads(json.dumps(x).replace("LABEL0", b.labels[0])) if not isinstance(x, str) else x for x in lines]
    if head is not None and head["sides"] is None:
        head = {**head, "sides": b.digest}
    with pytest.raises(FileRefused, match=match):
        judgepage.read_verdicts(_file(tmp_path, b, real, head), b)


def test_an_empty_or_non_utf8_file_is_refused(built: tuple[str, judgepage.Blinding], tmp_path: Path) -> None:
    _, b = built
    path = tmp_path / "judgements.jsonl"
    path.write_text("", encoding="utf-8")
    with pytest.raises(FileRefused, match="isn't the judgements"):
        judgepage.read_verdicts(path, b)
    path.write_bytes(b"\xff\xfe")
    with pytest.raises(FileRefused, match="not a readable UTF-8 file"):
        judgepage.read_verdicts(path, b)


def test_the_tool_writes_the_page_decodes_and_refuses_without_a_traceback(
    tmp_path: Path, runs: list[Path], capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "judge.html"
    argv = ["--runs", *map(str, runs)]
    assert judgepage.main([*argv, "--out", str(out)]) == 2  # nothing closed yet
    assert "haven't closed" in capsys.readouterr().err
    closed.write_closed(BOTH)
    assert judgepage.main([*argv, "--out", str(out)]) == 0
    digest = re.search(r'const SIDES_DIGEST = "([^"]+)"', out.read_text(encoding="utf-8"))[1]  # type: ignore[index]
    assert digest in capsys.readouterr().out
    b = judgepage.Blinding((), (), digest, ())
    assert judgepage.main([*argv, "--verdicts", str(_file(tmp_path, b, []))]) == 0
    assert f"tally: unjudged {len(panelpage.panel_rows())}" in capsys.readouterr().out
    assert judgepage.main(["--runs", str(tmp_path / "nowhere.jsonl"), "--out", str(out)]) == 2
    assert "isn't a run file" in capsys.readouterr().err
    assert judgepage.main([*argv, "--verdicts", str(tmp_path / "missing.jsonl")]) == 2
    assert "missing.jsonl: not a readable" in capsys.readouterr().err
    assert judgepage.main([*argv, "--out", str(tmp_path / "no" / "such" / "page.html")]) == 2
    assert "a local file" in capsys.readouterr().err


def test_a_pick_of_the_only_side_with_an_object_is_a_forfeit_and_a_row_with_none_is_refused(tmp_path: Path) -> None:
    labels = ("f1 at seed 0", "f2 at seed 0", "f3 at seed 0")
    made = ((False, True), (True, True), (False, False))
    b = judgepage.Blinding((("x", "y"), ("y", "x"), ("x", "y")), labels, "sha256:0", made)
    got = judgepage.read_verdicts(
        _file(tmp_path, b, [{"row": labels[0], "verdict": "B"}, {"row": labels[1], "verdict": "B"}]), b
    )
    _, tally = judgepage.decode(got, b)
    assert dict(tally) == {"y better, the other made no object": 1, "x better": 1, "unjudged": 1}
    empty = judgepage.read_verdicts(_file(tmp_path, b, [{"row": labels[0], "verdict": "A"}]), b)
    assert judgepage.decode(empty, b)[1]["x picked, though it made no object"] == 1  # never a win for x
    for v, said in (("same", "same"), ("bad", "both bad")):  # delta 2, Exec N1: never tallied with judged rows
        level = judgepage.read_verdicts(_file(tmp_path, b, [{"row": labels[0], "verdict": v}]), b)
        assert dict(judgepage.decode(level, b)[1]) == {f"{said}, one side made no object": 1, "unjudged": 2}
    with pytest.raises(FileRefused, match="line 2: neither side of this row made an object"):
        judgepage.read_verdicts(_file(tmp_path, b, [{"row": labels[2], "verdict": "bad"}]), b)


def test_a_note_prints_without_a_terminals_escapes() -> None:
    b = judgepage.Blinding((("x", "y"),), ("f1 at seed 0",), "sha256:0", ((True, True),))
    lines, _ = judgepage.decode({"f1 at seed 0": ("same", "ok\x1b[2Kforged\ud800 é")}, b)
    assert lines == ["f1 at seed 0: same (A was x): ok\\u001b[2Kforged\\ud800 é"]
